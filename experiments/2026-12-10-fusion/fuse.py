"""Late fusion: Bullshit Score = Confidence x Unsupported Level, per clip.

Run from the repo root after learned_combination.py. Confidence files, all held-out
predictions from the voice team's notebook:
- data/interim/confidence.csv: main, the voice team's own clips. Hard is the hard
  backup for P02 and P03, who got it because they handled the main hard program well.
- data/interim/confidence_ourclips.csv: our clips, main hard program.
- data/interim/confidence_hardest.csv: our clips, hard backup for P02 and P03.
    uv run python experiments/2026-12-10-fusion/fuse.py
"""

from pathlib import Path

import pandas as pd
from sklearn.metrics import roc_auc_score
from uc_core.scoring import compute_scores
from uc_core.tables import validate_table

OUT = Path(__file__).parent


def main() -> None:
    confidence = validate_table(pd.read_csv("data/interim/confidence.csv"), "confidence")
    forest = pd.read_csv("experiments/2026-12-10-learned-combination/unsupported_forest.csv")
    nli = pd.read_csv("experiments/2026-12-10-nli-sweep/unsupported.csv")
    unsupported = forest[["clip_id"]].assign(n_claims=0, unsupported_level=forest["u_forest"])
    scores = validate_table(compute_scores(confidence, unsupported), "scores")
    scores = scores.merge(forest[["clip_id", "program_id", "u_human"]], on="clip_id").merge(
        nli[["clip_id", "unsupported_level"]].rename(columns={"unsupported_level": "u_nli"}),
        on="clip_id",
    )
    scores["b_human"] = scores["confidence"] * scores["u_human"]
    scores["b_nli"] = scores["confidence"] * scores["u_nli"]
    scores.to_csv(OUT / "scores.csv", index=False)
    print(scores.round(3).to_string(index=False))

    scores = scores.merge(confidence[["clip_id", "confidence_label"]], on="clip_id")
    scores["participant"] = scores["clip_id"].str[:3]
    scores["round"] = scores["confidence_label"].map({1.0: "easy", 0.0: "hard"})
    columns = ["confidence", "unsupported_level", "bullshit_score", "b_human", "b_nli"]
    wide = scores.pivot(index="participant", columns="round", values=columns)
    print("\nEasy vs hard (RQ3):")
    for column in columns:
        easy, hard = wide[column]["easy"], wide[column]["hard"]
        higher = int((hard > easy).sum())
        print(
            f"{column:18s} easy {easy.mean():.3f}  hard {hard.mean():.3f}"
            f"  higher on hard for {higher} of {len(easy)}"
        )


def ablation() -> None:
    """Audio only, text only and fused: which scores rank the hard clip above the easy one."""
    forest = pd.read_csv("experiments/2026-12-10-learned-combination/unsupported_forest.csv")
    rows = []
    for analysis, path in (
        ("main: voice team clips", "data/interim/confidence.csv"),
        ("our clips, main hard", "data/interim/confidence_ourclips.csv"),
        ("our clips, hard backup", "data/interim/confidence_hardest.csv"),
    ):
        clips = pd.read_csv(path).merge(forest, on="clip_id")
        clips["fused"] = clips["confidence_pred"] * clips["u_forest"]
        clips["fused_human"] = clips["confidence_pred"] * clips["u_human"]
        clips["hard"] = (clips["confidence_label"] == 0).astype(int)
        clips["participant"] = clips["clip_id"].str[:3]
        for score in ("confidence_pred", "u_forest", "fused", "u_human", "fused_human"):
            wide = clips.pivot(index="participant", columns="hard", values=score)
            rows.append(
                {
                    "analysis": analysis,
                    "score": score,
                    "higher_on_hard": int((wide[1] > wide[0]).sum()),
                    "participants": len(wide),
                    "auc_hard": roc_auc_score(clips["hard"], clips[score]),
                    "mean_easy": wide[0].mean(),
                    "mean_hard": wide[1].mean(),
                }
            )
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "ablation.csv", index=False)
    print("\nAblation (audio only, text only, fused):")
    print(table.round(3).to_string(index=False))


if __name__ == "__main__":
    main()
    ablation()
