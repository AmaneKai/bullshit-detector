from __future__ import annotations

from collections.abc import Sequence

import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    cohen_kappa_score,
    f1_score,
)


def f1_per_class(
    y_true: Sequence[str], y_pred: Sequence[str], labels: Sequence[str]
) -> dict[str, float]:
    scores = f1_score(y_true, y_pred, labels=list(labels), average=None, zero_division=0)
    return {label: float(s) for label, s in zip(labels, scores, strict=True)}


def accuracy(y_true: Sequence[str | bool], y_pred: Sequence[str | bool]) -> float:
    return float(accuracy_score(y_true, y_pred))


def cohen_kappa(a: Sequence[str | bool], b: Sequence[str | bool]) -> float:
    return float(cohen_kappa_score(a, b))


def compute_scores(confidence: pd.DataFrame, unsupported: pd.DataFrame) -> pd.DataFrame:
    merged = confidence[["clip_id", "confidence_pred"]].merge(
        unsupported[["clip_id", "unsupported_level"]], on="clip_id", how="inner"
    )
    merged = merged.rename(columns={"confidence_pred": "confidence"})
    merged["bullshit_score"] = merged["confidence"] * merged["unsupported_level"]
    return merged[["clip_id", "confidence", "unsupported_level", "bullshit_score"]]
