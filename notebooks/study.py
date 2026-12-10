from __future__ import annotations

import subprocess
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
from uc_core.scoring import cohen_kappa
from uc_language.annotation import consensus, pair_agreement

ROOT = Path(__file__).resolve().parents[1]
INTERIM = ROOT / "data" / "interim"
LABELS = ROOT / "data" / "labels"
NLI_RUN = ROOT / "experiments" / "2026-12-10-nli-sweep"
FOREST_RUN = ROOT / "experiments" / "2026-12-10-learned-combination"
FUSION_RUN = ROOT / "experiments" / "2026-12-10-fusion"

BEST_THRESHOLD = 0.1
SECONDS_PER_MINUTE = 60
MAIN_ANALYSIS = "main: voice team clips"
EASY, HARD = "easy", "hard"
COLORS = {EASY: "#257de0", HARD: "#f47230"}
TEXT, MUTED = "#1f1f1f", "#8a8a8a"

SOURCES = {
    NLI_RUN: "uv run uc-language nli --config configs/nli-threshold-sweep.yaml "
    "--out experiments/2026-12-10-nli-sweep",
    FOREST_RUN: "uv run python experiments/2026-12-10-learned-combination/learned_combination.py",
    FUSION_RUN: "uv run python experiments/2026-12-10-fusion/fuse.py",
}

STEPS = [
    ["uv", "run", "uc-language", "nli", "--config", "configs/nli-threshold-sweep.yaml",
     "--out", "experiments/2026-12-10-nli-sweep"],
    ["uv", "run", "python", "experiments/2026-12-10-learned-combination/learned_combination.py"],
    ["uv", "run", "python", "experiments/2026-12-10-fusion/fuse.py"],
]  # fmt: skip


def read(path: Path) -> pd.DataFrame:
    if path.is_file():
        return pd.read_csv(path)
    hint = SOURCES.get(path.parent, "the pipeline step that writes it")
    raise FileNotFoundError(f"{path.relative_to(ROOT)} is missing. Run: {hint}")


def rerun() -> None:
    for step in STEPS:
        print("$", " ".join(step))
        subprocess.run(step, cwd=ROOT, check=True, capture_output=True, text=True)
    print("done")


def data_summary() -> pd.DataFrame:
    clips = read(INTERIM / "clips.csv")
    claims = read(INTERIM / "claims.csv").merge(clips[["clip_id", "participant_id"]])
    table = clips.groupby("participant_id").agg(
        clips=("clip_id", "count"), seconds=("duration_s", "sum")
    )
    table["minutes"] = (table.pop("seconds") / SECONDS_PER_MINUTE).round(1)
    table["claims"] = claims.groupby("participant_id")["claim_id"].count()
    table.loc["Total"] = table.sum()
    return table


def human_labels() -> pd.DataFrame:
    return read(LABELS / "claim_human.csv").astype(str)


def annotation_summary() -> pd.Series:
    human = human_labels()
    agreement = pair_agreement(human, "A1", "A2")
    final, undecided = consensus(human)
    summary = {
        "claims": int(agreement["n_claims"]),
        "A1 vs A2 agreement": round(agreement["percent_agreement"], 3),
        "A1 vs A2 kappa": round(agreement["kappa"], 3),
        "settled by A3": int(agreement["n_disagreements"]) - len(undecided),
        "three-way splits (no label)": len(undecided),
    }
    summary |= final["label"].value_counts().rename(lambda label: f"final {label}").to_dict()
    return pd.Series(summary)


METRICS = ["accuracy", "kappa", "binary_kappa", "false_unsupported_rate"]


def nli_summary() -> pd.DataFrame:
    sweep = read(NLI_RUN / "sweep.csv").assign(
        method=lambda d: "NLI, tau " + d["entailment_threshold"].astype(str)
    )
    ablation = read(NLI_RUN / "sweep_without_not_in_code.csv")
    ablation = ablation[ablation["entailment_threshold"] == BEST_THRESHOLD].assign(
        method=f"NLI, tau {BEST_THRESHOLD}, no 'does not' rule"
    )
    tfidf = read(NLI_RUN / "baseline_tfidf.csv")
    tfidf = tfidf.loc[[tfidf["kappa"].idxmax()]].assign(method="TF-IDF (best threshold)")
    table = pd.concat([sweep, ablation, tfidf])
    return table.set_index("method")[METRICS].round(3)


def forest_summary() -> tuple[pd.DataFrame, pd.DataFrame]:
    seeds = read(FOREST_RUN / "metrics_by_seed.csv").drop(columns="seed")
    robustness = read(FOREST_RUN / "robustness.csv").set_index(["held_out_by", "inputs"])
    return seeds.agg(["mean", "min", "max"]).round(3), robustness.round(3)


def scores() -> pd.DataFrame:
    table = read(FUSION_RUN / "scores.csv")
    labels = read(INTERIM / "confidence.csv")[["clip_id", "confidence_label"]]
    table = table.merge(labels, on="clip_id")
    table["round"] = table.pop("confidence_label").map({1.0: EASY, 0.0: HARD})
    table["participant"] = table["clip_id"].str[:3]
    return table


def score_table() -> pd.DataFrame:
    columns = [
        "clip_id",
        "round",
        "program_id",
        "confidence",
        "unsupported_level",
        "bullshit_score",
    ]
    ranked = scores().sort_values("bullshit_score", ascending=False)[columns]
    return ranked.set_index("clip_id").round(2)


def easy_vs_hard(column: str) -> pd.DataFrame:
    wide = scores().pivot(index="participant", columns="round", values=column)[[EASY, HARD]]
    wide["change"] = wide[HARD] - wide[EASY]
    wide.loc["mean"] = wide.mean()
    return wide.round(2)


def ablation_table() -> pd.DataFrame:
    table = read(FUSION_RUN / "ablation.csv")
    return table.set_index(["analysis", "score"]).round(2)


def voice_check() -> pd.DataFrame:
    return read(FUSION_RUN / "voice_nested.csv").set_index("model").round(3)


def _style(ax: plt.Axes, title: str, ylabel: str) -> None:
    ax.set_title(title, loc="left", color=TEXT, fontsize=11)
    ax.set_ylabel(ylabel, color=MUTED)
    ax.spines[["top", "right"]].set_visible(False)
    ax.spines[["left", "bottom"]].set_color(MUTED)
    ax.tick_params(colors=MUTED)
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.8)
    ax.set_axisbelow(True)


LABEL_GAP = 0.06


def spread_labels(values: pd.Series, span: float) -> pd.Series:
    if values.empty or span <= 0:
        return values
    placed, last = {}, None
    for name, value in values.sort_values().items():
        position = value if last is None else max(value, last + LABEL_GAP * span)
        placed[name], last = position, position
    return pd.Series(placed)


def plot_easy_vs_hard(column: str, title: str, ylabel: str) -> plt.Figure:
    wide = easy_vs_hard(column).drop(index="mean")
    fig, ax = plt.subplots(figsize=(5, 3.2))
    for _, row in wide.iterrows():
        ax.plot([0, 1], [row[EASY], row[HARD]], color=MUTED, linewidth=2, zorder=1)
    for x, side in enumerate([EASY, HARD]):
        ax.scatter([x] * len(wide), wide[side], s=64, color=COLORS[side], edgecolor="white",
                   linewidth=2, zorder=2)  # fmt: skip
    span = wide[[EASY, HARD]].to_numpy().max() - wide[[EASY, HARD]].to_numpy().min()
    for participant, y in spread_labels(wide[HARD], span).items():
        ax.annotate(participant, (1.06, y), va="center", color=TEXT, fontsize=9)
    ax.set_xticks([0, 1], ["Easy", "Hard"])
    ax.set_xlim(-0.3, 1.4)
    _style(ax, title, ylabel)
    return fig


def plot_scores() -> plt.Figure:
    table = scores().sort_values("bullshit_score")
    fig, ax = plt.subplots(figsize=(5, 3.6))
    colors = [COLORS[side] for side in table["round"]]
    ax.barh(
        table["clip_id"],
        table["bullshit_score"],
        color=colors,
        height=0.7,
        edgecolor="white",
        linewidth=2,
    )
    for y, value in enumerate(table["bullshit_score"]):
        ax.annotate(f"{value:.2f}", (value, y), xytext=(4, 0), textcoords="offset points",
                    va="center", color=TEXT, fontsize=9)  # fmt: skip
    _style(ax, "Bullshit Score per clip (B = C x U)", "")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", color="#e6e6e6", linewidth=0.8)
    handles = [plt.Rectangle((0, 0), 1, 1, color=COLORS[side]) for side in (EASY, HARD)]
    ax.legend(handles, ["Easy", "Hard"], frameon=False, loc="lower right")
    return fig


LABEL_ORDER = ["supported", "unsupported", "contradicted"]
KAPPA_AXIS_TOP = 0.5
REFERENCE = "#b3b3b3"
GRID = "#e6e6e6"


def final_labels() -> pd.Series:
    final, _ = consensus(human_labels())
    return final.set_index("claim_id")["label"]


def _grid(ax: plt.Axes, table: pd.DataFrame, title: str, rows: str, columns: str) -> None:
    ax.imshow(table.to_numpy(), cmap="Blues", vmin=0)
    peak = table.to_numpy().max()
    for (row, column), count in table.stack().items():
        ink = "white" if count > peak / 2 else TEXT
        ax.text(LABEL_ORDER.index(column), LABEL_ORDER.index(row), count, ha="center", va="center",
                color=ink, fontsize=11)  # fmt: skip
    ax.set_xticks(range(3), LABEL_ORDER, color=MUTED)
    ax.set_yticks(range(3), LABEL_ORDER, color=MUTED)
    ax.set_xlabel(columns, color=MUTED)
    ax.set_ylabel(rows, color=MUTED)
    ax.set_title(title, loc="left", color=TEXT, fontsize=11)
    ax.tick_params(length=0)
    ax.spines[:].set_visible(False)


def crosstab(rows: pd.Series, columns: pd.Series) -> pd.DataFrame:
    table = pd.crosstab(rows, columns)
    return table.reindex(index=LABEL_ORDER, columns=LABEL_ORDER, fill_value=0)


def plot_annotator_grid() -> plt.Figure:
    wide = human_labels().pivot(index="claim_id", columns="annotator_id", values="label")
    fig, ax = plt.subplots(figsize=(4.4, 3.8))
    _grid(ax, crosstab(wide["A1"], wide["A2"]), "A1 against A2 (247 claims)", "A1", "A2")
    return fig


def plot_nli_grid() -> plt.Figure:
    truth = final_labels()
    nli = read(NLI_RUN / f"claim_nli_{BEST_THRESHOLD}.csv").set_index("claim_id")["label"]
    table = crosstab(truth, nli.reindex(truth.index))
    fig, ax = plt.subplots(figsize=(4.4, 3.8))
    _grid(ax, table, f"NLI (tau {BEST_THRESHOLD}) against the final labels", "Humans", "NLI")
    return fig


def plot_threshold_sweep() -> plt.Figure:
    series = {
        "with 'does not' rule": read(NLI_RUN / "sweep.csv"),
        "without it": read(NLI_RUN / "sweep_without_not_in_code.csv"),
    }
    fig, ax = plt.subplots(figsize=(5, 3.2))
    series = {name: table.sort_values("entailment_threshold") for name, table in series.items()}
    for table, color in zip(series.values(), [COLORS[EASY], COLORS[HARD]], strict=True):
        ax.plot(table["entailment_threshold"], table["binary_kappa"], color=color, linewidth=2,
                marker="o", markersize=7, markeredgecolor="white")  # fmt: skip
    ends = pd.Series({name: table["binary_kappa"].iloc[-1] for name, table in series.items()})
    last_x = max(table["entailment_threshold"].max() for table in series.values())
    for name, y in spread_labels(ends, KAPPA_AXIS_TOP).items():
        ax.annotate(name, (last_x, y), xytext=(6, 0), textcoords="offset points", va="center",
                    color=TEXT, fontsize=9)  # fmt: skip
    ax.set(xlim=(0, 0.75), ylim=(0, KAPPA_AXIS_TOP))
    _style(ax, "NLI kappa (supported or not) by threshold", "kappa")
    ax.set_xlabel("entailment threshold tau", color=MUTED)
    return fig


def checker_kappas() -> pd.Series:
    sweep = read(NLI_RUN / "sweep.csv").set_index("entailment_threshold")
    tfidf = read(NLI_RUN / "baseline_tfidf.csv")
    forest = read(FOREST_RUN / "metrics_by_seed.csv")
    return pd.Series(
        {
            "TF-IDF": tfidf["binary_kappa"].max(),
            f"NLI rule (tau {BEST_THRESHOLD})": sweep.loc[BEST_THRESHOLD, "binary_kappa"],
            "Random forest (post hoc)": forest["binary_kappa"].mean(),
        }
    )


def human_kappa() -> float:
    wide = human_labels().pivot(index="claim_id", columns="annotator_id", values="label")
    both = wide[["A1", "A2"]].dropna() == "supported"
    return cohen_kappa(both["A1"].tolist(), both["A2"].tolist())


def _reference_line(ax: plt.Axes, x: float, text: str, bars: int) -> None:
    ax.axvline(x, color=REFERENCE, linestyle="--", linewidth=1.5, zorder=0)
    ax.set_ylim(-0.5, bars - 0.5 + 0.6)
    ax.annotate(text, (x, bars - 0.45), xytext=(4, 0), textcoords="offset points", color=MUTED,
                fontsize=9, va="center")  # fmt: skip


def _bar_labels(ax: plt.Axes, values: pd.Series) -> None:
    for y, value in enumerate(values):
        ax.annotate(f"{value:.2f}", (value, y), xytext=(4, 0), textcoords="offset points",
                    va="center", color=TEXT, fontsize=9,
                    bbox={"facecolor": "white", "edgecolor": "none", "pad": 1})  # fmt: skip


def plot_checkers() -> plt.Figure:
    kappas = checker_kappas()
    fig, ax = plt.subplots(figsize=(5, 2.8))
    ax.barh(kappas.index, kappas.to_numpy(), color=COLORS[EASY], height=0.6)
    _bar_labels(ax, kappas)
    _reference_line(ax, human_kappa(), f"A1 vs A2: {human_kappa():.2f}", len(kappas))
    _style(ax, "Agreement with humans, supported or not (kappa)", "")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, 0.75)
    return fig


def unsupported_by_clip() -> pd.DataFrame:
    forest = read(FOREST_RUN / "unsupported_forest.csv").set_index("clip_id")
    nli = read(NLI_RUN / "unsupported.csv").set_index("clip_id")["unsupported_level"]
    return forest.assign(u_nli=nli)


def plot_u_agreement() -> plt.Figure:
    table = unsupported_by_clip()
    fig, axes = plt.subplots(1, 2, figsize=(7, 3.4), sharey=True)
    for ax, (column, name) in zip(
        axes, [("u_nli", "NLI rule"), ("u_forest", "Random forest")], strict=True
    ):
        ax.plot([0, 1], [0, 1], color=REFERENCE, linestyle="--", linewidth=1)
        ax.scatter(
            table["u_human"],
            table[column],
            s=64,
            color=COLORS[EASY],
            edgecolor="white",
            linewidth=2,
        )
        r = table["u_human"].corr(table[column])
        _style(ax, f"{name}: r = {r:.2f}", "")
        ax.set_xlabel("U from human labels", color=MUTED)
        ax.set(xlim=(-0.05, 0.85), ylim=(-0.05, 0.85))
    axes[0].set_ylabel("U from the method", color=MUTED)
    fig.suptitle(
        "Unsupported Level per clip against the human labels", x=0.02, ha="left", color=TEXT
    )
    fig.tight_layout()
    return fig


QUADRANTS = {
    (1, 1): "confident, unsupported:\nprobe",
    (0, 1): "unsure, unsupported:\nhint",
    (1, 0): "confident, supported",
    (0, 0): "unsure, supported:\nencourage",
}


def plot_fusion_map() -> plt.Figure:
    table = scores()
    c_mid, u_mid = table["confidence"].mean(), table["unsupported_level"].mean()
    fig, ax = plt.subplots(figsize=(5.6, 4.2))
    ax.axvline(c_mid, color=REFERENCE, linewidth=1)
    ax.axhline(u_mid, color=REFERENCE, linewidth=1)
    for side in (EASY, HARD):
        part = table[table["round"] == side]
        ax.scatter(part["confidence"], part["unsupported_level"], s=72, color=COLORS[side],
                   edgecolor="white", linewidth=2, label=side, zorder=2)  # fmt: skip
    for row in table.itertuples():
        ax.annotate(row.clip_id, (row.confidence, row.unsupported_level), xytext=(5, 4),
                    textcoords="offset points", color=TEXT, fontsize=8)  # fmt: skip
    for (right, top), text in QUADRANTS.items():
        ax.text(0.98 if right else 0.02, 0.98 if top else 0.02, text, transform=ax.transAxes,
                ha="right" if right else "left", va="top" if top else "bottom", color=MUTED,
                fontsize=8)  # fmt: skip
    _style(ax, "Each clip by Confidence and Unsupported Level", "U (claims not supported)")
    ax.set(xlim=(0.25, 0.72), ylim=(-0.12, 0.85))
    ax.set_xlabel("C (voice confidence)   lines: study averages", color=MUTED)
    ax.legend(frameon=False, loc="center left", bbox_to_anchor=(1.0, 0.5))
    return fig


ABLATION_NAMES = {
    "confidence_pred": "Audio only: C",
    "u_forest": "Text only: U forest",
    "fused": "Fused: B",
    "u_human": "Text only: U human",
    "fused_human": "Fused with U human",
}


def plot_ablation() -> plt.Figure:
    table = read(FUSION_RUN / "ablation.csv")
    table = table[table["analysis"] == MAIN_ANALYSIS].set_index("score")["auc_hard"]
    table = table.rename(index=ABLATION_NAMES).iloc[::-1]
    fig, ax = plt.subplots(figsize=(5, 3))
    ax.barh(table.index, table.to_numpy(), color=COLORS[HARD], height=0.6)
    _bar_labels(ax, table)
    _reference_line(ax, 0.5, "chance", len(table))
    _style(ax, "Which score ranks hard clips above easy ones (AUC)", "")
    ax.grid(axis="y", visible=False)
    ax.set_xlim(0, 1.05)
    return fig
