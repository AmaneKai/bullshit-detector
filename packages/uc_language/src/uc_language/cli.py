"""Command line interface of `uc_language`."""

from __future__ import annotations

import typer

app = typer.Typer(
    help="Language branch (Team L): transcript to Unsupported Level.", no_args_is_help=True
)

MODULES = ["transcribe", "claims", "keys", "nli", "baseline", "unsupported", "annotation"]


@app.callback()
def main() -> None:
    """Run one stage of this package."""


@app.command("modules")
def list_modules() -> None:
    """Print the modules of this package. Each module will get its own command."""
    for module in MODULES:
        typer.echo(module)
