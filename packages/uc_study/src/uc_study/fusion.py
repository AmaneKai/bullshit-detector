from __future__ import annotations

import pandas as pd


def compute_scores(confidence: pd.DataFrame, unsupported: pd.DataFrame) -> pd.DataFrame:
    merged = confidence[["clip_id", "confidence_pred"]].merge(
        unsupported[["clip_id", "unsupported_level"]], on="clip_id", how="inner"
    )
    merged = merged.rename(columns={"confidence_pred": "confidence"})
    merged["bullshit_score"] = merged["confidence"] * merged["unsupported_level"]
    return merged[["clip_id", "confidence", "unsupported_level", "bullshit_score"]]
