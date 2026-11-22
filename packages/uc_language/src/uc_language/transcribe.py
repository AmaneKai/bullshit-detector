from __future__ import annotations

import json
from collections.abc import Callable, Iterable
from pathlib import Path

from uc_core import paths
from uc_core.errors import CacheError, TranscriptionError
from uc_core.schemas import Word

from uc_language import config
from uc_language.sessions import decode_session


class Transcriber:
    def __init__(self, model_size: str = config.WHISPER_MODEL) -> None:
        self.model_size = model_size
        self._model = None

    def _load(self):
        from faster_whisper import WhisperModel

        return WhisperModel(
            self.model_size,
            device="cpu",
            compute_type=config.WHISPER_COMPUTE_TYPE,
            download_root=str(paths.models_dir() / "whisper"),
        )

    def transcribe(self, audio_path: Path, clip_id: str) -> list[Word]:
        if self._model is None:
            self._model = self._load()
        segments, _ = self._model.transcribe(
            decode_session(audio_path),
            language=config.WHISPER_LANGUAGE,
            beam_size=config.WHISPER_BEAM_SIZE,
            initial_prompt=config.FILLER_PROMPT,
            vad_filter=False,
            word_timestamps=True,
        )
        words = [
            Word(clip_id=clip_id, word=item.word.strip(), start_s=item.start, end_s=item.end)
            for segment in segments
            for item in (segment.words or [])
            if item.word.strip()
        ]
        if not words:
            raise TranscriptionError(f"no speech was transcribed in {audio_path}")
        return words


def read_cache(cache_path: Path, model_size: str) -> dict[str, list[Word]]:
    if not cache_path.is_file():
        return {}
    try:
        payload = json.loads(cache_path.read_text())
        if payload.get("model") != model_size:
            return {}
        return {
            clip_id: [Word.model_validate(item) for item in items]
            for clip_id, items in payload["words"].items()
        }
    except (json.JSONDecodeError, KeyError, AttributeError, TypeError, ValueError) as error:
        raise CacheError(f"transcript cache is unreadable, delete {cache_path}: {error}") from error


def write_cache(cache_path: Path, model_size: str, words: dict[str, list[Word]]) -> None:
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "model": model_size,
        "words": {clip_id: [w.model_dump() for w in items] for clip_id, items in words.items()},
    }
    cache_path.write_text(json.dumps(payload, indent=1))


def words_for(
    clips: Iterable[tuple[str, Path]],
    cache_path: Path,
    transcriber_factory: Callable[[], Transcriber] = Transcriber,
) -> dict[str, list[Word]]:
    clips = list(clips)
    model_size = config.WHISPER_MODEL
    cached = read_cache(cache_path, model_size)
    missing = [(clip_id, path) for clip_id, path in clips if clip_id not in cached]
    if missing:
        transcriber = transcriber_factory()
        for clip_id, path in missing:
            cached[clip_id] = transcriber.transcribe(path, clip_id)
        write_cache(cache_path, transcriber.model_size, cached)
    return {clip_id: cached[clip_id] for clip_id, _ in clips}
