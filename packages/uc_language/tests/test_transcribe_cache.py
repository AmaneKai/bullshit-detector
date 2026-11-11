from pathlib import Path

import pytest
from uc_core.errors import CacheError
from uc_core.schemas import Word
from uc_language.transcribe import read_cache, words_for, write_cache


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


def test_cache_of_another_model_counts_as_empty(tmp_path) -> None:
    cache = tmp_path / "t.json"
    write_cache(cache, "tiny.en", {"a": [Word(clip_id="a", word="x", start_s=0, end_s=1)]})
    assert read_cache(cache, "base.en") == {}


def test_corrupt_cache_is_reported(tmp_path) -> None:
    cache = tmp_path / "t.json"
    cache.write_text("{not json")
    with pytest.raises(CacheError):
        read_cache(cache, "base.en")
