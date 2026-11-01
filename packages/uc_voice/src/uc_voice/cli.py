"""Command line interface of `uc_voice`."""

from __future__ import annotations

import typer

app = typer.Typer(help="Voice branch (Team V): audio to Confidence.", no_args_is_help=True)

MODULES = ["preprocess", "acoustic", "emotion", "speaker_norm", "aggregate", "labels", "model"]


@app.callback()
def main() -> None:
    """Run one stage of this package."""


@app.command("modules")
def list_modules() -> None:
    """Print the modules of this package. Each module will get its own command."""
    for module in MODULES:
        typer.echo(module)
