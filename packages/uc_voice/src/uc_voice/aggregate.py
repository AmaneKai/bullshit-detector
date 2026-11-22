from __future__ import annotations

from collections.abc import Sequence

import pandas as pd

from uc_voice import config


def summarize_emotion(table: pd.DataFrame, labels: Sequence[str] = config.EMOTION_LABELS) -> dict:
    return {
        f"{label}_{stat}": float(getattr(table[label], stat)())
        for label in labels
        for stat in ("mean", "std")
    }


def clip_features_raw(clip_id: str, acoustic_row: dict, windows: pd.DataFrame) -> dict:
    return {"clip_id": clip_id, **acoustic_row, **summarize_emotion(windows)}
