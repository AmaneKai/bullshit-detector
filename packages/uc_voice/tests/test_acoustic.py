import numpy as np
import pytest
from uc_core.config import SAMPLE_RATE_HZ
from uc_core.errors import InvalidAudioError
from uc_voice.acoustic import extract_acoustic_features
from uc_voice.preprocess import cut_windows, load_waveform, validate_waveform

TONE_HZ = 220


def tone(seconds: float) -> np.ndarray:
    times = np.arange(int(seconds * SAMPLE_RATE_HZ)) / SAMPLE_RATE_HZ
    return (0.5 * np.sin(2 * np.pi * TONE_HZ * times)).astype(np.float32)


def silence(seconds: float) -> np.ndarray:
    return np.zeros(int(seconds * SAMPLE_RATE_HZ), dtype=np.float32)


def test_one_long_gap_between_two_tones_is_one_pause() -> None:
    features = extract_acoustic_features(np.concatenate([tone(1.0), silence(0.8), tone(1.0)]))
    assert features.pause_count == 1
    assert features.longest_pause_s == pytest.approx(0.8, abs=0.1)


def test_short_gap_is_not_counted_as_a_pause() -> None:
    features = extract_acoustic_features(np.concatenate([tone(1.0), silence(0.2), tone(1.0)]))
    assert features.pause_count == 0


def test_latency_is_the_leading_silence() -> None:
    features = extract_acoustic_features(np.concatenate([silence(0.7), tone(1.0)]))
    assert features.latency_s == pytest.approx(0.7, abs=0.1)


@pytest.mark.parametrize(
    "bad_waveform",
    [
        np.zeros(SAMPLE_RATE_HZ),
        np.full(SAMPLE_RATE_HZ, np.nan),
        np.ones(100),
        np.ones((2, SAMPLE_RATE_HZ)),
    ],
)
def test_invalid_waveforms_are_rejected(bad_waveform) -> None:
    with pytest.raises(InvalidAudioError):
        validate_waveform(bad_waveform, "bad")


def test_missing_and_undecodable_files_are_reported(tmp_path) -> None:
    with pytest.raises(InvalidAudioError):
        load_waveform(tmp_path / "absent.wav")
    broken = tmp_path / "broken.wav"
    broken.write_bytes(b"not audio")
    with pytest.raises(InvalidAudioError):
        load_waveform(broken)


def test_windows_are_one_second_long_and_the_partial_tail_is_dropped() -> None:
    windows = cut_windows(tone(3.5))
    assert len(windows) == 3
    assert all(len(w) == SAMPLE_RATE_HZ for w in windows)
