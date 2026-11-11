from __future__ import annotations

from pathlib import Path

import librosa
import numpy as np
from uc_core.config import SAMPLE_RATE_HZ
from uc_core.errors import InvalidAudioError

from uc_voice import config


def duration_seconds(waveform: np.ndarray) -> float:
    return len(waveform) / SAMPLE_RATE_HZ


def validate_waveform(waveform: np.ndarray, label: str) -> np.ndarray:
    if waveform.ndim != 1:
        raise InvalidAudioError(f"{label}: expected mono audio, got {waveform.ndim} dimensions")
    if not np.isfinite(waveform).all():
        raise InvalidAudioError(f"{label}: audio contains NaN or infinite values")
    if duration_seconds(waveform) < config.MIN_CLIP_SECONDS:
        raise InvalidAudioError(f"{label}: clip is shorter than {config.MIN_CLIP_SECONDS} s")
    if not waveform.any():
        raise InvalidAudioError(f"{label}: clip is digital silence")
    return waveform


def load_waveform(path: Path) -> np.ndarray:
    if not path.is_file():
        raise InvalidAudioError(f"audio file not found: {path}")
    try:
        waveform, _ = librosa.load(path, sr=SAMPLE_RATE_HZ, mono=True)
    except (OSError, ValueError, RuntimeError) as error:
        raise InvalidAudioError(f"could not decode {path}: {error}") from error
    return validate_waveform(waveform, path.name)


def cut_windows(
    waveform: np.ndarray, window_seconds: float = config.WINDOW_SECONDS
) -> list[np.ndarray]:
    size = int(window_seconds * SAMPLE_RATE_HZ)
    return [waveform[start : start + size] for start in range(0, len(waveform) - size + 1, size)]
