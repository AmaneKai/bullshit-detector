from __future__ import annotations

import hashlib
import json
import subprocess
import wave
from collections.abc import Callable, Iterable, Mapping, Sequence
from pathlib import Path

import numpy as np
import pandas as pd
from uc_core import common
from uc_core.common import (
    SAMPLE_RATE_HZ,
    CacheError,
    InvalidAudioError,
    PipelineError,
    TranscriptionError,
)
from uc_core.tables import Word

from uc_language import config
from uc_language.claims import split_sentences, strip_fillers

SEGMENT_COLUMNS = ["session_id", "participant_id", "round", "program_id", "start_s", "end_s"]
INT16_SCALE = 32767


def decode_session(audio_path: Path) -> np.ndarray:
    if not audio_path.is_file():
        raise InvalidAudioError(f"audio file not found: {audio_path}")
    command = ["ffmpeg", "-v", "error", "-i", str(audio_path), "-vn", "-ac", "1"]
    command += ["-ar", str(SAMPLE_RATE_HZ), "-f", "f32le", "-"]
    try:
        result = subprocess.run(command, capture_output=True, check=True)
    except FileNotFoundError as error:
        raise PipelineError("ffmpeg is not installed; install it to decode recordings") from error
    except subprocess.CalledProcessError as error:
        raise InvalidAudioError(
            f"ffmpeg could not decode {audio_path}: {error.stderr.decode()}"
        ) from error
    return np.frombuffer(result.stdout, dtype="<f4").copy()


def write_wav(path: Path, samples: np.ndarray) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    pcm = (np.clip(samples, -1.0, 1.0) * INT16_SCALE).astype("<i2")
    with wave.open(str(path), "wb") as handle:
        handle.setnchannels(1)
        handle.setsampwidth(2)
        handle.setframerate(SAMPLE_RATE_HZ)
        handle.writeframes(pcm.tobytes())
    return path


def read_wav(path: Path) -> np.ndarray:
    if not path.is_file():
        raise InvalidAudioError(f"session audio not found: {path}")
    with wave.open(str(path), "rb") as handle:
        if handle.getframerate() != SAMPLE_RATE_HZ or handle.getnchannels() != 1:
            raise InvalidAudioError(f"{path.name}: expected 16 kHz mono audio")
        frames = handle.readframes(handle.getnframes())
    return np.frombuffer(frames, dtype="<i2").astype(np.float32) / INT16_SCALE


def format_timestamp(seconds: float) -> str:
    minutes, remainder = divmod(int(seconds), 60)
    return f"{minutes:02d}:{remainder:02d}"


def transcript_lines(words: Sequence[Word]) -> list[str]:
    return [
        f"[{format_timestamp(sentence[0].start_s)}-{format_timestamp(sentence[-1].end_s)}] "
        f"{strip_fillers(' '.join(word.word for word in sentence))}"
        for sentence in split_sentences(words)
    ]


def validate_segments(segments: pd.DataFrame, durations: dict[str, float]) -> pd.DataFrame:
    missing = [name for name in SEGMENT_COLUMNS if name not in segments.columns]
    if missing:
        raise PipelineError(f"segments lack columns: {missing}")
    unknown = sorted(set(segments["session_id"]) - set(durations))
    if unknown:
        raise PipelineError(f"segments name sessions without audio: {unknown}")
    ordered = segments.sort_values(["session_id", "start_s"]).reset_index(drop=True)
    for row in ordered.itertuples():
        if not 0 <= row.start_s < row.end_s <= durations[row.session_id]:
            raise PipelineError(
                f"segment {row.Index} of {row.session_id} lies outside the session "
                f"({row.start_s} to {row.end_s}, session is {durations[row.session_id]:.1f} s)"
            )
    overlaps = ordered.groupby("session_id")["start_s"].shift(-1) < ordered["end_s"]
    if overlaps.any():
        raise PipelineError(
            f"segments overlap in {sorted(set(ordered.loc[overlaps, 'session_id']))}"
        )
    return ordered


def clip_id_for(participant_id: str, round_number: int) -> str:
    return f"{participant_id}_r{round_number}"


def cut_clips(
    segments: pd.DataFrame, sessions: dict[str, np.ndarray]
) -> tuple[pd.DataFrame, dict[str, np.ndarray]]:
    ordered = validate_segments(
        segments, {name: len(samples) / SAMPLE_RATE_HZ for name, samples in sessions.items()}
    )
    waveforms: dict[str, list[np.ndarray]] = {}
    programs: dict[str, tuple[str, str, int, str]] = {}
    for row in ordered.itertuples():
        clip_id = clip_id_for(row.participant_id, int(row.round))
        first, last = round(row.start_s * SAMPLE_RATE_HZ), round(row.end_s * SAMPLE_RATE_HZ)
        waveforms.setdefault(clip_id, []).append(sessions[row.session_id][first:last])
        programs.setdefault(clip_id, (clip_id, row.participant_id, int(row.round), row.program_id))
        if programs[clip_id][3] != row.program_id:
            raise PipelineError(f"{clip_id} has segments for two programs")
    joined = {clip_id: np.concatenate(parts) for clip_id, parts in waveforms.items()}
    table = pd.DataFrame(
        [
            {
                "clip_id": clip_id,
                "participant_id": participant_id,
                "round": round_number,
                "program_id": program_id,
                "duration_s": len(joined[clip_id]) / SAMPLE_RATE_HZ,
            }
            for clip_id, participant_id, round_number, program_id in programs.values()
        ]
    )
    return table, joined


def session_time(segments: pd.DataFrame, clip_id: str, clip_s: float) -> tuple[str, float]:
    """Map a time inside a clip back to (session_id, seconds into the session recording)."""
    rows = segments[
        segments.apply(lambda r: clip_id_for(r.participant_id, int(r["round"])) == clip_id, axis=1)
    ].sort_values("start_s")
    if rows.empty:
        raise PipelineError(f"no segment belongs to clip {clip_id}")
    elapsed = 0.0
    for row in rows.itertuples():
        length = row.end_s - row.start_s
        if clip_s < elapsed + length:
            return row.session_id, row.start_s + clip_s - elapsed
        elapsed += length
    last = rows.iloc[-1]
    return last.session_id, float(last.end_s)


def mmss(seconds: float) -> str:
    whole = int(seconds)
    return f"{whole // 60:02d}:{whole % 60:02d}"


def claim_times(claims: pd.DataFrame, segments: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for claim in claims.itertuples():
        session, start = session_time(segments, claim.clip_id, claim.start_s)
        _, end = session_time(segments, claim.clip_id, max(claim.end_s - 0.01, claim.start_s))
        rows.append(
            {
                "claim_id": claim.claim_id,
                "session_id": session,
                "start": mmss(start),
                "end": mmss(end),
                "text": claim.text,
            }
        )
    return pd.DataFrame(rows)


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
            download_root=str(common.models_dir() / "whisper"),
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


def write_cache(
    cache_path: Path,
    model_size: str,
    words: dict[str, list[Word]],
    audio: Mapping[str, str | None] | None = None,
) -> None:
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "model": model_size,
        "words": {clip_id: [w.model_dump() for w in items] for clip_id, items in words.items()},
        "audio": dict(audio or {}),
    }
    cache_path.write_text(json.dumps(payload, indent=1))


def cached_audio(cache_path: Path) -> dict[str, str | None]:
    """Fingerprints of the audio each cached transcript came from."""
    if not cache_path.is_file():
        return {}
    return dict(json.loads(cache_path.read_text()).get("audio", {}))


def fingerprint(path: Path) -> str | None:
    """SHA-1 of the audio file, so a cut with the same clip ID but new audio is not reused."""
    return hashlib.sha1(path.read_bytes()).hexdigest() if path.is_file() else None


def words_for(
    clips: Iterable[tuple[str, Path]],
    cache_path: Path,
    transcriber_factory: Callable[[], Transcriber] = Transcriber,
) -> dict[str, list[Word]]:
    clips = list(clips)
    model_size = config.WHISPER_MODEL
    cached = read_cache(cache_path, model_size)
    audio = cached_audio(cache_path) if cached else {}
    current = {clip_id: fingerprint(path) for clip_id, path in clips}
    missing = [
        (clip_id, path)
        for clip_id, path in clips
        if clip_id not in cached or clip_id not in audio or audio[clip_id] != current[clip_id]
    ]
    if missing:
        transcriber = transcriber_factory()
        for clip_id, path in missing:
            cached[clip_id] = transcriber.transcribe(path, clip_id)
            audio[clip_id] = current[clip_id]
        write_cache(cache_path, transcriber.model_size, cached, audio)
    return {clip_id: cached[clip_id] for clip_id, _ in clips}
