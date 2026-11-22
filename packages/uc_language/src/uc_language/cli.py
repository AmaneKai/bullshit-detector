from __future__ import annotations

import json
from pathlib import Path
from typing import Annotated

import pandas as pd
import typer
import yaml
from uc_core import paths
from uc_core.io import read_table, write_table

from uc_language import config
from uc_language.annotation import consensus, sweep_thresholds
from uc_language.claims import claims_from_words
from uc_language.keys import load_keys
from uc_language.nli import NliChecker, pair_scores
from uc_language.sessions import (
    cut_clips,
    decode_session,
    read_wav,
    transcript_lines,
    write_wav,
)
from uc_language.transcribe import words_for

app = typer.Typer(
    help="Language branch (Team L): transcript to Unsupported Level.", no_args_is_help=True
)

MODULES = [
    "sessions",
    "transcribe",
    "claims",
    "keys",
    "nli",
    "baseline",
    "unsupported",
    "annotation",
]


def resolve(path: str | Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else paths.repo_root() / path


def read_input(inputs: dict, name: str, table: str) -> pd.DataFrame:
    return read_table(resolve(inputs[name]), table)


@app.callback()
def main() -> None:
    pass


@app.command("modules", help="Print the modules of this package.")
def list_modules() -> None:
    for module in MODULES:
        typer.echo(module)


def repo_relative(path: Path) -> str:
    root = paths.repo_root()
    return str(path.relative_to(root)) if path.is_relative_to(root) else str(path)


@app.command(
    "session",
    help="Convert a session recording to 16 kHz mono and write a timestamped transcript.",
)
def run_session(
    audio: Annotated[Path, typer.Option(help="Session recording (m4a, mp4, wav).")],
    session_id: Annotated[str, typer.Option(help="Short ID for the session, such as S01.")],
    out: Annotated[Path, typer.Option(help="Folder for session files.")] = Path(
        "data/interim/sessions"
    ),
) -> None:
    folder = resolve(out)
    wav_path = write_wav(folder / f"{session_id}.wav", decode_session(audio))
    words = words_for([(session_id, wav_path)], folder / "transcripts.json")[session_id]
    lines = transcript_lines(words)
    (folder / f"{session_id}.txt").write_text("\n".join(lines) + "\n")
    typer.echo(f"{wav_path} and {session_id}.txt written; {len(lines)} sentences")


@app.command(
    "cut",
    help="Cut session audio into one clip per participant and round, and write the clips table.",
)
def run_cut(
    segments: Annotated[Path, typer.Option(help="CSV of segments to keep.")] = Path(
        "data/interim/segments.csv"
    ),
    sessions: Annotated[Path, typer.Option(help="Folder with <session_id>.wav files.")] = Path(
        "data/interim/sessions"
    ),
    raw_out: Annotated[Path, typer.Option(help="Folder for the clip audio.")] = Path("data/raw"),
    clips_out: Annotated[Path, typer.Option(help="Path of the clips table.")] = Path(
        "data/interim/clips.csv"
    ),
) -> None:
    table = pd.read_csv(resolve(segments))
    waves = {
        name: read_wav(resolve(sessions) / f"{name}.wav")
        for name in sorted(set(table["session_id"]))
    }
    clips, clip_waves = cut_clips(table, waves)
    audio_paths = {
        clip_id: write_wav(resolve(raw_out) / f"{clip_id}.wav", samples)
        for clip_id, samples in clip_waves.items()
    }
    clips["audio_path"] = clips["clip_id"].map(lambda c: repo_relative(audio_paths[c]))
    write_table(clips, resolve(clips_out), "clips")
    typer.echo(f"{len(clips)} clips written to {resolve(clips_out)}")


@app.command(
    "transcribe",
    help="Transcribe every clip, split it into claims, and write words and claims.",
)
def run_transcribe(
    clips: Annotated[Path, typer.Option(help="Path to the clips table.")],
    out: Annotated[Path, typer.Option(help="Folder for words and claims.")],
) -> None:
    clips_table = read_table(resolve(clips), "clips")
    words = words_for(
        ((row.clip_id, resolve(row.audio_path)) for row in clips_table.itertuples()),
        paths.interim_dir() / "transcripts.json",
    )
    word_rows = [w.model_dump() for items in words.values() for w in items]
    claim_rows = [
        c.model_dump()
        for clip_id, items in words.items()
        for c in claims_from_words(clip_id, items)
    ]
    write_table(pd.DataFrame(word_rows), out / "words.csv", "words")
    write_table(pd.DataFrame(claim_rows), out / "claims.csv", "claims")
    typer.echo(f"{len(word_rows)} words and {len(claim_rows)} claims written to {out}")


@app.command(
    "nli",
    help="Run NLI once on the human-tagged claims. Compare each threshold with the humans.",
)
def run_nli(
    config_path: Annotated[Path, typer.Option("--config", help="Experiment config (YAML).")],
    out: Annotated[Path, typer.Option(help="Output folder of the run.")],
) -> None:
    cfg = yaml.safe_load(config_path.read_text())
    inputs = cfg["inputs"]
    claims = read_input(inputs, "claims", "claims")
    clips = read_input(inputs, "clips", "clips")
    keys = load_keys(resolve(inputs["keys"]))
    human, pending = consensus(read_input(inputs, "human", "claim_human"))
    if pending:
        typer.echo(f"{len(pending)} claims need an adjudicator and are skipped: {pending}")
    tagged = claims[claims["claim_id"].isin(human["claim_id"])].merge(
        clips[["clip_id", "program_id"]], on="clip_id"
    )
    unknown = sorted(set(tagged["program_id"]) - set(keys))
    if unknown:
        raise typer.BadParameter(f"no answer key for programs: {unknown}")
    scorer = NliChecker(cfg.get("model", {}).get("checkpoint", config.NLI_MODEL))
    scores = {
        row.claim_id: pair_scores(
            scorer, row.text, keys[row.program_id].facts, keys[row.program_id].not_in_code
        )
        for row in tagged.itertuples()
    }
    metrics, tables = sweep_thresholds(scores, human, cfg["sweep"]["entailment_threshold"])
    out.mkdir(parents=True, exist_ok=True)
    metrics.to_csv(out / "sweep.csv", index=False)
    (out / "sweep.json").write_text(json.dumps(metrics.to_dict("records"), indent=2) + "\n")
    for threshold, table in tables.items():
        write_table(table, out / f"claim_nli_{threshold}.csv", "claim_nli")
    typer.echo(metrics.round(3).to_string(index=False))
