"""Evaluation metrics: MAE, Pearson r, R², weighted Cohen's kappa and per-class F1."""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from sklearn.metrics import cohen_kappa_score, f1_score, mean_absolute_error, r2_score


def mae(y_true: Sequence[float], y_pred: Sequence[float]) -> float:
    return float(mean_absolute_error(y_true, y_pred))


def pearson_r(y_true: Sequence[float], y_pred: Sequence[float]) -> float:
    """Return Pearson r. Return NaN when either input is constant."""
    a, b = np.asarray(y_true, dtype=float), np.asarray(y_pred, dtype=float)
    if len(a) < 2 or np.std(a) == 0 or np.std(b) == 0:
        return float("nan")
    return float(np.corrcoef(a, b)[0, 1])


def r2(y_true: Sequence[float], y_pred: Sequence[float]) -> float:
    return float(r2_score(y_true, y_pred))


def weighted_kappa(a: Sequence[int], b: Sequence[int], weights: str = "quadratic") -> float:
    """Return weighted Cohen's kappa for two raters. `weights` is `linear` or `quadratic`."""
    return float(cohen_kappa_score(a, b, weights=weights))


def f1_per_class(
    y_true: Sequence[str], y_pred: Sequence[str], labels: Sequence[str]
) -> dict[str, float]:
    """Return one F1 value for each label in `labels`."""
    scores = f1_score(y_true, y_pred, labels=list(labels), average=None, zero_division=0)
    return {label: float(s) for label, s in zip(labels, scores, strict=True)}
