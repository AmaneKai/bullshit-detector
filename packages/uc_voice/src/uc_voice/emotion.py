from __future__ import annotations

import os
from collections.abc import Sequence
from typing import Protocol

import numpy as np
import pandas as pd
import torch
from torch import nn
from transformers import Wav2Vec2Model, Wav2Vec2PreTrainedModel
from uc_core import common
from uc_core.common import SAMPLE_RATE_HZ

from uc_voice import config
from uc_voice.acoustic import cut_windows


def summarize_emotion(table: pd.DataFrame, labels: Sequence[str] = config.EMOTION_LABELS) -> dict:
    return {
        f"{label}_{stat}": float(getattr(table[label], stat)())
        for label in labels
        for stat in ("mean", "std")
    }


def clip_features_raw(clip_id: str, acoustic_row: dict, windows: pd.DataFrame) -> dict:
    return {"clip_id": clip_id, **acoustic_row, **summarize_emotion(windows)}


class RegressionHead(nn.Module):
    def __init__(self, model_config) -> None:
        super().__init__()
        self.dense = nn.Linear(model_config.hidden_size, model_config.hidden_size)
        self.dropout = nn.Dropout(model_config.final_dropout)
        self.out_proj = nn.Linear(model_config.hidden_size, model_config.num_labels)

    def forward(self, features: torch.Tensor) -> torch.Tensor:
        features = self.dropout(features)
        features = torch.tanh(self.dense(features))
        return self.out_proj(self.dropout(features))


class EmotionModel(Wav2Vec2PreTrainedModel):
    def __init__(self, model_config) -> None:
        super().__init__(model_config)
        self.wav2vec2 = Wav2Vec2Model(model_config)
        self.classifier = RegressionHead(model_config)
        self.post_init()

    def forward(self, input_values: torch.Tensor) -> torch.Tensor:
        pooled = self.wav2vec2(input_values)[0].mean(dim=1)
        return self.classifier(pooled)


class WindowScorer(Protocol):
    def predict(self, windows: np.ndarray) -> np.ndarray: ...


def pick_device(name: str | None = None) -> str:
    requested = name or os.environ.get("UC_DEVICE")
    if requested:
        return requested
    if torch.cuda.is_available():
        return "cuda"
    return "mps" if torch.backends.mps.is_available() else "cpu"


class EmotionPredictor:
    def __init__(
        self,
        model_name: str = config.EMOTION_MODEL,
        device: str | None = None,
        batch_size: int = config.EMOTION_BATCH_SIZE,
    ) -> None:
        cache = str(common.models_dir() / "huggingface")
        self.device = pick_device(device)
        self.batch_size = batch_size
        self._model = EmotionModel.from_pretrained(model_name, cache_dir=cache).eval()
        self._model.to(self.device)

    def predict(self, windows: np.ndarray) -> np.ndarray:
        batches = [
            self._predict_batch(windows[start : start + self.batch_size])
            for start in range(0, len(windows), self.batch_size)
        ]
        return np.concatenate(batches) if batches else np.empty((0, len(config.EMOTION_LABELS)))

    def _predict_batch(self, batch: np.ndarray) -> np.ndarray:
        values = torch.from_numpy(normalize_windows(batch)).to(self.device)
        with torch.inference_mode():
            return self._model(values).float().cpu().numpy()


def normalize_windows(windows: np.ndarray) -> np.ndarray:
    windows = np.asarray(windows, dtype=np.float32)
    centered = windows - windows.mean(axis=1, keepdims=True)
    scale = np.sqrt(windows.var(axis=1, keepdims=True) + config.NORMALIZE_EPSILON)
    return (centered / scale).astype(np.float32)


def tail_of(waveform: np.ndarray, window_seconds: float) -> np.ndarray | None:
    size = int(window_seconds * SAMPLE_RATE_HZ)
    tail = waveform[(len(waveform) // size) * size :]
    return tail if len(tail) >= config.MIN_TAIL_SECONDS * SAMPLE_RATE_HZ else None


def emotion_over_time(
    scorer: WindowScorer,
    waveform: np.ndarray,
    window_seconds: float = config.WINDOW_SECONDS,
) -> pd.DataFrame:
    full = cut_windows(waveform, window_seconds)
    scores = [scorer.predict(np.stack(full))] if full else []
    starts = [index * window_seconds for index in range(len(full))]
    tail = tail_of(waveform, window_seconds)
    if tail is not None:
        scores.append(scorer.predict(tail[np.newaxis, :]))
        starts.append(len(full) * window_seconds)
    table = pd.DataFrame(np.concatenate(scores), columns=list(config.EMOTION_LABELS))
    table.insert(0, "t_start", starts)
    table.insert(0, "window_idx", range(len(table)))
    return table
