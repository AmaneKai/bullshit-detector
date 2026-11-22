from __future__ import annotations

import subprocess
import wave
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import pandas as pd
from uc_core.config import SAMPLE_RATE_HZ
from uc_core.errors import InvalidAudioError, PipelineError
from uc_core.schemas import Word

from uc_language.claims import split_sentences
from uc_language.text import strip_fillers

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
