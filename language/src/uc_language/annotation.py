from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path

import pandas as pd
from uc_core.scoring import accuracy, cohen_kappa, f1_per_class
from uc_core.tables import CLAIM_LABELS, CONTRADICTED, SUPPORTED, UNSUPPORTED

from uc_language.nli import (
    AnswerKey,
    PairScore,
    decide,
    label_by_threshold,
    tfidf_support_scores,
)


def export_sample(claims: pd.DataFrame, n: int, seed: int, path: Path) -> pd.DataFrame:
    sample = claims.sample(n=min(n, len(claims)), random_state=seed).sort_values("claim_id")
    sheet = sample[["claim_id", "clip_id", "text"]].assign(label="")
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.to_csv(path, index=False)
    return sheet


SHEET_PREFIX = "tags_"
SHORT_LABELS = {"s": SUPPORTED, "u": UNSUPPORTED, "c": CONTRADICTED}


def tagging_sheet(claims: pd.DataFrame, clips: pd.DataFrame) -> pd.DataFrame:
    sheet = claims.merge(clips[["clip_id", "program_id"]], on="clip_id", how="left")
    sheet = sheet[["claim_id", "clip_id", "program_id", "text"]].sort_values("claim_id")
    return sheet.assign(label="", missing_from_key="", note="").reset_index(drop=True)


def key_lines(key: AnswerKey, code: str | None) -> list[str]:
    lines = [f"## {key.program_id}", "", "Facts in the answer key:", ""]
    lines += [f"{n}. {fact}" for n, fact in enumerate(key.facts, start=1)]
    if key.not_in_code:
        lines += ["", "The code does NOT do these:", ""]
        lines += [f"- {fact}" for fact in key.not_in_code]
    if code is not None:
        lines += ["", "Code:", "", "```c", code.rstrip(), "```"]
    return lines + [""]


def key_sheet(
    keys: Mapping[str, AnswerKey], program_ids: Sequence[str], code_dir: Path | None
) -> str:
    lines = ["# Answer keys and code for tagging", ""]
    for program_id in sorted(set(program_ids)):
        code_path = code_dir / f"{program_id}.c" if code_dir else None
        code = code_path.read_text() if code_path and code_path.exists() else None
        lines += key_lines(keys[program_id], code)
    return "\n".join(lines)


def annotator_of(path: Path) -> str:
    """tags_A1.csv and tags_A1_2.csv both belong to annotator A1."""
    return path.stem.removeprefix(SHEET_PREFIX).split("_")[0]


def next_sheet_path(folder: Path, annotator: str) -> Path:
    """Return tags_<ID>.csv, or tags_<ID>_2.csv, _3 and so on if it exists. Never overwrite."""
    path, batch = folder / f"{SHEET_PREFIX}{annotator}.csv", 2
    while path.exists():
        path, batch = folder / f"{SHEET_PREFIX}{annotator}_{batch}.csv", batch + 1
    return path


def sheet_rows(folder: Path, annotator: str | None = None) -> pd.DataFrame:
    """All rows of the sheets in `folder`, optionally of one annotator only."""
    sheets = [
        pd.read_csv(path, dtype=str)
        for path in sorted(folder.glob(f"{SHEET_PREFIX}*.csv"))
        if annotator is None or annotator_of(path) == annotator
    ]
    return pd.concat(sheets, ignore_index=True) if sheets else pd.DataFrame(columns=["claim_id"])


def new_claims_only(sheet: pd.DataFrame, folder: Path) -> pd.DataFrame:
    """Drop the claims that already sit in a sheet in `folder`."""
    done = set(sheet_rows(folder)["claim_id"]) if folder.exists() else set()
    return sheet[~sheet["claim_id"].isin(done)].reset_index(drop=True)


def write_tagging_sheets(
    sheet: pd.DataFrame, annotators: Sequence[str], folder: Path
) -> list[Path]:
    if any("_" in annotator for annotator in annotators):
        raise ValueError("annotator IDs must not contain '_'")
    folder.mkdir(parents=True, exist_ok=True)
    written = []
    for annotator in annotators:
        path = next_sheet_path(folder, annotator)
        sheet.to_csv(path, index=False)
        written.append(path)
    return written


def normalize_label(value: object) -> str | None:
    text = "" if pd.isna(value) else str(value).strip().lower()
    if not text:
        return None
    label = SHORT_LABELS.get(text, text)
    if label not in CLAIM_LABELS:
        raise ValueError(f"unknown label '{value}'; use supported, unsupported or contradicted")
    return label


def read_tagging_sheets(folder: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    tags, missing = [], []
    for path in sorted(folder.glob(f"{SHEET_PREFIX}*.csv")):
        annotator = annotator_of(path)
        sheet = pd.read_csv(path, dtype=str)
        for row in sheet.itertuples():
            label = normalize_label(row.label)
            if label is None:
                continue
            tags.append({"claim_id": row.claim_id, "annotator_id": annotator, "label": label})
            flagged = str(row.missing_from_key).strip().lower() in {"x", "y", "yes", "1", "true"}
            missing.append(
                {"claim_id": row.claim_id, "annotator_id": annotator, "missing": flagged}
            )
    columns = ["claim_id", "annotator_id", "label"]
    return pd.DataFrame(tags, columns=columns), pd.DataFrame(
        missing, columns=["claim_id", "annotator_id", "missing"]
    )


def pair_agreement(human: pd.DataFrame, first: str, second: str) -> dict[str, float]:
    wide = human.pivot(index="claim_id", columns="annotator_id", values="label")
    both = wide[[first, second]].dropna()
    if both.empty:
        raise ValueError(f"{first} and {second} share no tagged claim")
    a, b = both[first].tolist(), both[second].tolist()
    return {
        "n_claims": float(len(both)),
        "percent_agreement": accuracy(a, b),
        "kappa": cohen_kappa(a, b),
        "n_disagreements": float(sum(x != y for x, y in zip(a, b, strict=True))),
    }


def consensus(human: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    labels, pending = {}, []
    for claim_id, group in human.groupby("claim_id"):
        ranked = Counter(group["label"]).most_common()
        if len(group) < 2 or (len(ranked) > 1 and ranked[0][1] == ranked[1][1]):
            pending.append(str(claim_id))
        else:
            labels[str(claim_id)] = ranked[0][0]
    table = pd.DataFrame({"claim_id": list(labels), "label": list(labels.values())})
    return table, sorted(pending)


def share_or_nan(flags: Sequence[bool]) -> float:
    return sum(flags) / len(flags) if flags else float("nan")


def compare_to_human(nli: pd.DataFrame, human: pd.DataFrame) -> dict[str, float]:
    both = nli[["claim_id", "label"]].merge(
        human[["claim_id", "label"]], on="claim_id", suffixes=("_nli", "_human")
    )
    if both.empty:
        raise ValueError("no claim has both an NLI label and a human label")
    predicted, truth = both["label_nli"].tolist(), both["label_human"].tolist()
    nli_supported = [label == SUPPORTED for label in predicted]
    human_supported = [label == SUPPORTED for label in truth]
    nli_where_human_supported = [
        n for n, h in zip(nli_supported, human_supported, strict=True) if h
    ]
    nli_where_human_not = [n for n, h in zip(nli_supported, human_supported, strict=True) if not h]
    return {
        "n_claims": float(len(both)),
        "accuracy": accuracy(truth, predicted),
        "kappa": cohen_kappa(truth, predicted),
        **{f"f1_{k}": v for k, v in f1_per_class(truth, predicted, CLAIM_LABELS).items()},
        "binary_accuracy": accuracy(human_supported, nli_supported),
        "binary_kappa": cohen_kappa(human_supported, nli_supported),
        "false_unsupported_rate": 1 - share_or_nan(nli_where_human_supported),
        "false_supported_rate": share_or_nan(nli_where_human_not),
    }


def sweep_thresholds(
    scores: Mapping[str, Sequence[PairScore]],
    human: pd.DataFrame,
    thresholds: Sequence[float],
    contradiction_threshold: float = 0.5,
    use_not_in_code: bool = True,
) -> tuple[pd.DataFrame, dict[float, pd.DataFrame]]:
    tables: dict[float, pd.DataFrame] = {}
    rows = []
    for threshold in thresholds:
        decided = [
            decide(
                claim_id,
                claim_scores,
                threshold,
                contradiction_threshold,
                use_not_in_code=use_not_in_code,
            ).model_dump()
            for claim_id, claim_scores in scores.items()
        ]
        tables[threshold] = pd.DataFrame(decided)
        rows.append(
            {"entailment_threshold": threshold, **compare_to_human(tables[threshold], human)}
        )
    return pd.DataFrame(rows), tables


def tfidf_sweep(
    claims: pd.DataFrame,
    keys: Mapping[str, AnswerKey],
    human: pd.DataFrame,
    thresholds: Sequence[float],
) -> pd.DataFrame:
    """Score the word-overlap baseline. `claims` needs claim_id, program_id and text."""
    scores: dict[str, float] = {}
    for program_id, group in claims.groupby("program_id"):
        similarity = tfidf_support_scores(group["text"].tolist(), keys[program_id].facts)
        scores.update(zip(group["claim_id"], similarity.tolist(), strict=True))
    rows = []
    for threshold in thresholds:
        labels = pd.DataFrame(
            {
                "claim_id": list(scores),
                "label": label_by_threshold(list(scores.values()), threshold),
            }
        )
        rows.append({"similarity_threshold": threshold, **compare_to_human(labels, human)})
    return pd.DataFrame(rows)


def best_threshold(metrics: pd.DataFrame, column: str) -> float:
    """Return the threshold with the highest kappa against the humans. Ties go to the first."""
    kappa = metrics["kappa"].fillna(float("-inf"))
    return float(metrics.loc[kappa.idxmax(), column])
