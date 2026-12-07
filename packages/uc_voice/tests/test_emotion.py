import numpy as np
import pandas as pd
import pytest
import soundfile
from typer.testing import CliRunner
from uc_core.common import SAMPLE_RATE_HZ
from uc_core.tables import read_table
from uc_voice import cli
from uc_voice.emotion import emotion_over_time, normalize_windows, pick_device


class FakeScorer:
    def predict(self, windows: np.ndarray) -> np.ndarray:
        level = windows.mean(axis=1, keepdims=True)
        return np.repeat(level, 3, axis=1)


def ramp(seconds: float) -> np.ndarray:
    return np.linspace(0.1, 0.9, int(seconds * SAMPLE_RATE_HZ), dtype=np.float32)


def test_whole_windows_are_scored_and_numbered() -> None:
    table = emotion_over_time(FakeScorer(), ramp(3.0))
    assert list(table["window_idx"]) == [0, 1, 2]
    assert list(table["t_start"]) == [0.0, 1.0, 2.0]
    assert list(table.columns) == ["window_idx", "t_start", "arousal", "dominance", "valence"]


def test_a_tail_of_half_a_window_or_more_is_kept() -> None:
    assert len(emotion_over_time(FakeScorer(), ramp(2.6))) == 3


def test_a_shorter_tail_is_dropped() -> None:
    assert len(emotion_over_time(FakeScorer(), ramp(2.4))) == 2


def test_windows_are_normalized_to_zero_mean_and_unit_variance() -> None:
    normalized = normalize_windows(np.stack([ramp(1.0), 3 * ramp(1.0)]))
    assert normalized.mean(axis=1) == pytest.approx(0, abs=1e-5)
    assert normalized.std(axis=1) == pytest.approx(1, abs=1e-3)


def test_device_comes_from_the_argument_then_the_environment(monkeypatch) -> None:
    monkeypatch.setenv("UC_DEVICE", "cpu")
    assert pick_device("mps") == "mps"
    assert pick_device() == "cpu"


class FakePredictor(FakeScorer):
    def __init__(self, device=None, batch_size=8) -> None:
        self.device = device


def test_analyze_command_writes_windows_and_clip_features(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("UC_ROOT", str(tmp_path))
    monkeypatch.setattr(cli, "EmotionPredictor", FakePredictor)
    rng = np.random.default_rng(0)
    audio = tmp_path / "a.wav"
    soundfile.write(audio, 0.2 * rng.standard_normal(SAMPLE_RATE_HZ * 3), SAMPLE_RATE_HZ)
    clips = pd.DataFrame(
        {
            "clip_id": ["P01_r1"],
            "participant_id": ["P01"],
            "round": [1],
            "program_id": ["p1"],
            "audio_path": ["a.wav"],
            "duration_s": [3.0],
        }
    )
    clips.to_csv(tmp_path / "clips.csv", index=False)
    result = CliRunner().invoke(cli.app, ["analyze", "--clips", "clips.csv", "--out", "out"])
    assert result.exit_code == 0, result.output
    windows = read_table(tmp_path / "out/windows.csv", "windows")
    features = read_table(tmp_path / "out/clip_features_raw.csv", "clip_features")
    assert len(windows) == 3
    assert {"pause_count", "mfcc_12", "arousal_mean", "valence_std"} <= set(features.columns)
