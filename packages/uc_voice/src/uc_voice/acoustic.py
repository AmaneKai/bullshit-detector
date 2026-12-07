from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import librosa
import numpy as np
from uc_core.common import SAMPLE_RATE_HZ, InvalidAudioError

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


@dataclass(frozen=True)
class AcousticFeatures:
    duration_s: float
    latency_s: float
    speech_s: float
    pause_count: int
    total_pause_s: float
    longest_pause_s: float
    voiced_fraction: float
    pitch_mean_hz: float
    pitch_sd_hz: float
    pitch_std_semitones: float
    pitch_range_hz: float
    intensity_mean_db: float
    intensity_sd_db: float
    mfcc_means: tuple[float, ...]

    def as_row(self) -> dict[str, float]:
        row = {name: value for name, value in vars(self).items() if name != "mfcc_means"}
        row.update({f"mfcc_{index}": value for index, value in enumerate(self.mfcc_means, start=1)})
        return row


def intensity_contour(waveform: np.ndarray) -> np.ndarray:
    size = round(3.2 / config.INTENSITY_MIN_PITCH_HZ * SAMPLE_RATE_HZ)
    hop = round(config.INTENSITY_STEP_SECONDS * SAMPLE_RATE_HZ)
    padded = np.pad(waveform.astype(np.float64), (size // 2, size // 2))
    total = np.concatenate([[0.0], np.cumsum(padded)])
    squares = np.concatenate([[0.0], np.cumsum(padded**2)])
    starts = np.arange(0, len(padded) - size + 1, hop)
    mean = (total[starts + size] - total[starts]) / size
    power = (squares[starts + size] - squares[starts]) / size - mean**2
    power = np.maximum(power, config.INTENSITY_FLOOR_POWER)
    return 10 * np.log10(power / config.INTENSITY_REFERENCE_POWER)


def run_bounds(mask: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    edges = np.flatnonzero(np.diff(np.concatenate([[False], mask, [False]]).astype(int)))
    return edges[0::2], edges[1::2]


def absorb_short_runs(mask: np.ndarray, value: bool, min_frames: float) -> np.ndarray:
    result = mask.copy()
    starts, stops = run_bounds(mask == value)
    for start, stop in zip(starts, stops, strict=True):
        if stop - start < min_frames:
            result[start:stop] = not value
    return result


def speech_intervals_seconds(waveform: np.ndarray) -> np.ndarray:
    contour = intensity_contour(waveform)
    sounding = contour > contour.max() + config.SILENCE_THRESHOLD_DB
    sounding = absorb_short_runs(
        sounding, False, config.MIN_SILENT_SECONDS / config.INTENSITY_STEP_SECONDS
    )
    sounding = absorb_short_runs(
        sounding, True, config.MIN_SOUNDING_SECONDS / config.INTENSITY_STEP_SECONDS
    )
    starts, stops = run_bounds(sounding)
    return np.column_stack([starts, stops]) * config.INTENSITY_STEP_SECONDS


def pauses_between(intervals: np.ndarray) -> np.ndarray:
    if len(intervals) < 2:
        return np.empty(0)
    return intervals[1:, 0] - intervals[:-1, 1]


def voiced_pitch_hz(waveform: np.ndarray) -> tuple[np.ndarray, float]:
    pitch_hz, _, _ = librosa.pyin(
        waveform,
        fmin=config.PITCH_MIN_HZ,
        fmax=config.PITCH_MAX_HZ,
        sr=SAMPLE_RATE_HZ,
        frame_length=config.PITCH_FRAME_LENGTH,
    )
    voiced = pitch_hz[~np.isnan(pitch_hz)]
    return voiced, len(voiced) / len(pitch_hz)


def pitch_summary(voiced_hz: np.ndarray) -> dict[str, float]:
    if len(voiced_hz) < config.MIN_VOICED_FRAMES:
        return {"mean_hz": 0.0, "sd_hz": 0.0, "std_semitones": 0.0, "range_hz": 0.0}
    low, high = np.percentile(voiced_hz, [5, 95])
    return {
        "mean_hz": float(voiced_hz.mean()),
        "sd_hz": float(voiced_hz.std()),
        "std_semitones": float(np.std(12 * np.log2(voiced_hz / np.median(voiced_hz)))),
        "range_hz": float(high - low),
    }


def mfcc_means(waveform: np.ndarray) -> tuple[float, ...]:
    coefficients = librosa.feature.mfcc(
        y=waveform,
        sr=SAMPLE_RATE_HZ,
        n_mfcc=config.N_MFCC + 1,
        n_fft=config.MFCC_FRAME_LENGTH,
        hop_length=round(config.INTENSITY_STEP_SECONDS * SAMPLE_RATE_HZ),
        n_mels=config.MFCC_N_MELS,
    )
    return tuple(float(value) for value in coefficients[1:].mean(axis=1))


def extract_acoustic_features(waveform: np.ndarray) -> AcousticFeatures:
    validate_waveform(waveform, "acoustic features input")
    intervals = speech_intervals_seconds(waveform)
    pauses = pauses_between(intervals)
    total = duration_seconds(waveform)
    contour = intensity_contour(waveform)
    voiced_hz, voiced_fraction = voiced_pitch_hz(waveform)
    pitch = pitch_summary(voiced_hz)
    return AcousticFeatures(
        duration_s=total,
        latency_s=float(intervals[0, 0]) if len(intervals) else total,
        speech_s=float((intervals[:, 1] - intervals[:, 0]).sum()) if len(intervals) else 0.0,
        pause_count=len(pauses),
        total_pause_s=float(pauses.sum()),
        longest_pause_s=float(pauses.max()) if len(pauses) else 0.0,
        voiced_fraction=voiced_fraction,
        pitch_mean_hz=pitch["mean_hz"],
        pitch_sd_hz=pitch["sd_hz"],
        pitch_std_semitones=pitch["std_semitones"],
        pitch_range_hz=pitch["range_hz"],
        intensity_mean_db=float(contour.mean()),
        intensity_sd_db=float(contour.std()),
        mfcc_means=mfcc_means(waveform),
    )


def acoustic_row_for(audio_path: Path) -> dict[str, float]:
    return extract_acoustic_features(load_waveform(audio_path)).as_row()
