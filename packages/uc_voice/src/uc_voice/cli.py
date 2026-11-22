from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Annotated

import pandas as pd
import typer
from uc_core import paths
from uc_core.io import read_table, write_table

from uc_voice import config
from uc_voice.acoustic import acoustic_row_for
from uc_voice.aggregate import clip_features_raw
from uc_voice.emotion import EmotionPredictor, emotion_over_time
from uc_voice.preprocess import load_waveform

app = typer.Typer(help="Voice branch (Team V): audio to Confidence.", no_args_is_help=True)

MODULES = ["preprocess", "acoustic", "emotion", "speaker_norm", "aggregate", "labels", "model"]


@app.callback()
def main() -> None:
    pass


@app.command("modules", help="Print the modules of this package.")
def list_modules() -> None:
    for module in MODULES:
        typer.echo(module)


@app.command(
    "analyze",
    help="Extract acoustic features and emotion per window for every clip.",
)
def run_analyze(
    clips: Annotated[Path, typer.Option(help="Path to the clips table.")] = Path(
        "data/interim/clips.csv"
    ),
    out: Annotated[Path, typer.Option(help="Folder for windows and clip_features_raw.")] = Path(
        "data/interim"
    ),
    batch_size: Annotated[int, typer.Option(help="Windows per emotion batch.")] = (
        config.EMOTION_BATCH_SIZE
    ),
    device: Annotated[
        str | None, typer.Option(help="cpu, mps or cuda. Default: best found.")
    ] = None,
) -> None:
    table = read_table(paths.resolve(clips), "clips")
    predictor = EmotionPredictor(device=device, batch_size=batch_size)
    window_tables, feature_rows = [], []
    with ProcessPoolExecutor(max_workers=config.ACOUSTIC_WORKERS) as pool:
        pending = [
            pool.submit(acoustic_row_for, paths.resolve(clip.audio_path))
            for clip in table.itertuples()
        ]
        for clip, acoustic in zip(table.itertuples(), pending, strict=True):
            windows = emotion_over_time(predictor, load_waveform(paths.resolve(clip.audio_path)))
            feature_rows.append(clip_features_raw(clip.clip_id, acoustic.result(), windows))
            window_tables.append(windows.assign(clip_id=clip.clip_id))
            typer.echo(f"{clip.clip_id}: {len(windows)} windows")
    folder = paths.resolve(out)
    write_table(pd.concat(window_tables, ignore_index=True), folder / "windows.csv", "windows")
    write_table(pd.DataFrame(feature_rows), folder / "clip_features_raw.csv", "clip_features")
    typer.echo(f"{len(feature_rows)} clips written to {folder}")
