from __future__ import annotations

from collections.abc import Sequence

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    cohen_kappa_score,
    f1_score,
    mean_absolute_error,
    r2_score,
    roc_auc_score,
)


def mae(y_true: Sequence[float], y_pred: Sequence[float]) -> float:
    return float(mean_absolute_error(y_true, y_pred))


def pearson_r(y_true: Sequence[float], y_pred: Sequence[float]) -> float:
    a, b = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    if len(a) < 2 or np.std(a) == 0 or np.std(b) == 0:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


def r2(y_true: Sequence[float], y_pred: Sequence[float]) -> float:
    return float(r2_score(y_true, y_pred))


def weighted_kappa(a: Sequence[int], b: Sequence[int], weights: str = "quadratic") -> float:
    return float(cohen_kappa_score(a, b, weights=weights))


def f1_per_class(
    y_true: Sequence[str], y_pred: Sequence[str], labels: Sequence[str]
) -> dict[str, float]:
    scores = f1_score(y_true, y_pred, labels=list(labels), average=None, zero_division=0)
    return {label: float(s) for label, s in zip(labels, scores, strict=True)}


def accuracy(y_true: Sequence[str | bool], y_pred: Sequence[str | bool]) -> float:
    return float(accuracy_score(y_true, y_pred))


def cohen_kappa(a: Sequence[str | bool], b: Sequence[str | bool]) -> float:
    return float(cohen_kappa_score(a, b))


def safe_auc(truth: Sequence[bool], scores: Sequence[float]) -> float:
    if len(truth) != len(scores):
        raise ValueError(f"truth has {len(truth)} items but scores has {len(scores)}")
    if len(set(truth)) < 2:
        return float("nan")
    return float(roc_auc_score(truth, scores))


def compute_scores(confidence: pd.DataFrame, unsupported: pd.DataFrame) -> pd.DataFrame:
    merged = confidence[["clip_id", "confidence_pred"]].merge(
        unsupported[["clip_id", "unsupported_level"]], on="clip_id", how="inner"
    )
    merged = merged.rename(columns={"confidence_pred": "confidence"})
    merged["bullshit_score"] = merged["confidence"] * merged["unsupported_level"]
    return merged[["clip_id", "confidence", "unsupported_level", "bullshit_score"]]
