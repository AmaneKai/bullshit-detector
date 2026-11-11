from __future__ import annotations

from dataclasses import dataclass

import librosa
import numpy as np
from uc_core.config import SAMPLE_RATE_HZ

from uc_voice import config
from uc_voice.preprocess import duration_seconds, validate_waveform


@dataclass(frozen=True)
class AcousticFeatures:
    duration_s: float
    latency_s: float
    speech_s: float
    pause_count: int
    total_pause_s: float
    longest_pause_s: float
    pitch_std_semitones: float


def speech_intervals_seconds(waveform: np.ndarray) -> np.ndarray:
    samples = librosa.effects.split(
        waveform,
        top_db=config.SILENCE_TOP_DB,
        frame_length=config.SPLIT_FRAME_LENGTH,
        hop_length=config.SPLIT_HOP_LENGTH,
    )
    return samples / SAMPLE_RATE_HZ


def pauses_between(intervals: np.ndarray) -> np.ndarray:
    if len(intervals) < 2:
        return np.empty(0)
    gaps = intervals[1:, 0] - intervals[:-1, 1]
    return gaps[gaps >= config.LONG_PAUSE_SECONDS]


def pitch_std_semitones(waveform: np.ndarray) -> float:
    pitch_hz, _, _ = librosa.pyin(
        waveform,
        fmin=config.PITCH_MIN_HZ,
        fmax=config.PITCH_MAX_HZ,
        sr=SAMPLE_RATE_HZ,
        frame_length=config.PITCH_FRAME_LENGTH,
    )
    voiced_hz = pitch_hz[~np.isnan(pitch_hz)]
    if len(voiced_hz) < config.MIN_VOICED_FRAMES:
        return 0.0
    return float(np.std(12 * np.log2(voiced_hz / np.median(voiced_hz))))


def extract_acoustic_features(waveform: np.ndarray) -> AcousticFeatures:
    validate_waveform(waveform, "acoustic features input")
    intervals = speech_intervals_seconds(waveform)
    pauses = pauses_between(intervals)
    total = duration_seconds(waveform)
    return AcousticFeatures(
        duration_s=total,
        latency_s=float(intervals[0, 0]) if len(intervals) else total,
        speech_s=float((intervals[:, 1] - intervals[:, 0]).sum()) if len(intervals) else 0.0,
        pause_count=len(pauses),
        total_pause_s=float(pauses.sum()),
        longest_pause_s=float(pauses.max()) if len(pauses) else 0.0,
        pitch_std_semitones=pitch_std_semitones(waveform),
    )
