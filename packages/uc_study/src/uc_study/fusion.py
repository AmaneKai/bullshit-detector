"""Join Confidence and Unsupported Level. Compute the Bullshit Score."""

from __future__ import annotations

import pandas as pd


def compute_scores(confidence: pd.DataFrame, unsupported: pd.DataFrame) -> pd.DataFrame:
    """Return the `scores` table: Bullshit Score = Confidence x Unsupported Level.

    `confidence` holds `clip_id` and `confidence_pred`. `unsupported` holds `clip_id` and
    `unsupported_level`. Only clips present in both tables appear in the result.
    """
    merged = confidence[["clip_id", "confidence_pred"]].merge(
        unsupported[["clip_id", "unsupported_level"]], on="clip_id", how="inner"
    )
    merged = merged.rename(columns={"confidence_pred": "confidence"})
    merged["bullshit_score"] = merged["confidence"] * merged["unsupported_level"]
    return merged[["clip_id", "confidence", "unsupported_level", "bullshit_score"]]
