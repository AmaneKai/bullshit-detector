from pathlib import Path

import numpy as np
import pandas as pd
import pytest
from typer.testing import CliRunner
from uc_core.common import SAMPLE_RATE_HZ, CacheError, InvalidAudioError, PipelineError
from uc_core.tables import Word, read_table
from uc_language import cli
from uc_language.audio import (
    cut_clips,
    format_timestamp,
    read_cache,
    read_wav,
    transcript_lines,
    words_for,
    write_cache,
    write_wav,
)


def tone(seconds: float, level: float) -> np.ndarray:
    return np.full(int(seconds * SAMPLE_RATE_HZ), level, dtype=np.float32)


def segments(rows: list[tuple]) -> pd.DataFrame:
    return pd.DataFrame(
        rows,
        columns=["session_id", "participant_id", "round", "program_id", "start_s", "end_s"],
    )


def test_wav_round_trip_keeps_samples(tmp_path) -> None:
    samples = tone(1.0, 0.25)
    read_back = read_wav(write_wav(tmp_path / "a.wav", samples))
    assert len(read_back) == len(samples)
    assert read_back == pytest.approx(samples, abs=1e-4)


def test_read_wav_rejects_a_missing_file(tmp_path) -> None:
    with pytest.raises(InvalidAudioError):
        read_wav(tmp_path / "none.wav")


def test_timestamp_format() -> None:
    assert format_timestamp(125.9) == "02:05"


def test_transcript_lines_split_at_sentence_ends() -> None:
    words = [
        Word(clip_id="S", word=w, start_s=i, end_s=i + 0.5)
        for i, w in enumerate(["It", "loops.", "Then", "um", "it", "stops."])
    ]
    assert transcript_lines(words) == ["[00:00-00:01] It loops.", "[00:02-00:05] Then it stops."]


def test_cut_joins_segments_of_one_round_and_skips_the_rest() -> None:
    session = np.concatenate([tone(2, 0.1), tone(2, 0.9), tone(2, 0.2), tone(2, 0.9)])
    table = segments(
        [
            ("S01", "P01", 1, "p1", 0, 2),
            ("S01", "P01", 1, "p1", 4, 6),
            ("S01", "P01", 2, "p6", 6, 8),
        ]
    )
    clips, waves = cut_clips(table, {"S01": session})
    assert list(clips["clip_id"]) == ["P01_r1", "P01_r2"]
    assert clips.loc[0, "duration_s"] == pytest.approx(4.0)
    assert waves["P01_r1"].max() == pytest.approx(0.2)
    assert waves["P01_r2"].min() == pytest.approx(0.9)


def test_cut_rejects_overlapping_segments() -> None:
    table = segments([("S01", "P01", 1, "p1", 0, 3), ("S01", "P01", 1, "p1", 2, 4)])
    with pytest.raises(PipelineError, match="overlap"):
        cut_clips(table, {"S01": tone(5, 0.1)})


def test_cut_rejects_segments_past_the_end() -> None:
    with pytest.raises(PipelineError, match="outside"):
        cut_clips(segments([("S01", "P01", 1, "p1", 0, 9)]), {"S01": tone(5, 0.1)})


def test_cut_rejects_one_round_with_two_programs() -> None:
    table = segments([("S01", "P01", 1, "p1", 0, 1), ("S01", "P01", 1, "p6", 2, 3)])
    with pytest.raises(PipelineError, match="two programs"):
        cut_clips(table, {"S01": tone(5, 0.1)})


def test_cut_rejects_unknown_sessions() -> None:
    with pytest.raises(PipelineError, match="without audio"):
        cut_clips(segments([("S09", "P01", 1, "p1", 0, 1)]), {"S01": tone(5, 0.1)})


def test_session_and_cut_commands(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("UC_ROOT", str(tmp_path))
    monkeypatch.setattr(cli, "decode_session", lambda path: tone(6, 0.3))
    monkeypatch.setattr(
        cli,
        "words_for",
        lambda clips, cache: {
            clips[0][0]: [Word(clip_id=clips[0][0], word="Hello.", start_s=0, end_s=1)]
        },
    )
    runner = CliRunner()
    result = runner.invoke(cli.app, ["session", "--audio", "x.m4a", "--session-id", "S01"])
    assert result.exit_code == 0, result.output
    assert (tmp_path / "data/interim/sessions/S01.wav").exists()
    assert "[00:00-00:01] Hello." in (tmp_path / "data/interim/sessions/S01.txt").read_text()
    segments([("S01", "P01", 1, "p1", 1, 5)]).to_csv(
        tmp_path / "data/interim/segments.csv", index=False
    )
    result = runner.invoke(cli.app, ["cut"])
    assert result.exit_code == 0, result.output
    clips = read_table(tmp_path / "data/interim/clips.csv", "clips")
    assert clips.loc[0, "audio_path"] == "language/clipped/P01_r1.wav"
    assert (tmp_path / "language/clipped/P01_r1.wav").exists()


def test_decode_session_reads_a_wav_through_ffmpeg(tmp_path) -> None:
    from uc_language.audio import decode_session

    path = write_wav(tmp_path / "a.wav", tone(1.0, 0.25))
    decoded = decode_session(path)
    assert len(decoded) == SAMPLE_RATE_HZ
    assert decoded.mean() == pytest.approx(0.25, abs=1e-3)


def test_decode_session_rejects_a_missing_file(tmp_path) -> None:
    from uc_language.audio import decode_session

    with pytest.raises(InvalidAudioError):
        decode_session(tmp_path / "none.m4a")


class FakeTranscriber:
    model_size = "base.en"
    calls: list[str] = []

    def transcribe(self, audio_path: Path, clip_id: str) -> list[Word]:
        FakeTranscriber.calls.append(clip_id)
        return [Word(clip_id=clip_id, word="loop", start_s=0.0, end_s=0.4)]


def test_only_missing_clips_are_transcribed(tmp_path) -> None:
    FakeTranscriber.calls = []
    cache = tmp_path / "t.json"
    clips = [("a", Path("a.wav")), ("b", Path("b.wav"))]
    words_for(clips[:1], cache, FakeTranscriber)
    result = words_for(clips, cache, FakeTranscriber)
    assert FakeTranscriber.calls == ["a", "b"]
    assert set(result) == {"a", "b"}


def test_new_audio_under_an_old_clip_id_is_transcribed_again(tmp_path) -> None:
    FakeTranscriber.calls = []
    cache, clip = tmp_path / "t.json", tmp_path / "P01_r1.wav"
    clip.write_bytes(b"old session")
    words_for([("P01_r1", clip)], cache, FakeTranscriber)
    words_for([("P01_r1", clip)], cache, FakeTranscriber)
    assert FakeTranscriber.calls == ["P01_r1"]
    clip.write_bytes(b"a different session")
    words_for([("P01_r1", clip)], cache, FakeTranscriber)
    assert FakeTranscriber.calls == ["P01_r1", "P01_r1"]


def test_cache_of_another_model_counts_as_empty(tmp_path) -> None:
    cache = tmp_path / "t.json"
    write_cache(cache, "tiny.en", {"a": [Word(clip_id="a", word="x", start_s=0, end_s=1)]})
    assert read_cache(cache, "base.en") == {}


def test_corrupt_cache_is_reported(tmp_path) -> None:
    cache = tmp_path / "t.json"
    cache.write_text("{not json")
    with pytest.raises(CacheError):
        read_cache(cache, "base.en")


def test_claim_times_map_clip_time_back_to_the_session() -> None:
    from uc_language.audio import claim_times

    segments = pd.DataFrame(
        {
            "session_id": ["S01", "S01"],
            "participant_id": ["P01", "P01"],
            "round": [2, 2],
            "program_id": ["p6", "p6"],
            "start_s": [100.0, 300.0],
            "end_s": [160.0, 330.0],
        }
    )
    claims = pd.DataFrame(
        {
            "claim_id": ["a", "b"],
            "clip_id": ["P01_r2", "P01_r2"],
            "text": ["x", "y"],
            "start_s": [5.0, 65.0],
            "end_s": [10.0, 70.0],
        }
    )
    table = claim_times(claims, segments).set_index("claim_id")
    assert table.loc["a", "start"] == "01:45"
    assert table.loc["b", "start"] == "05:05"
