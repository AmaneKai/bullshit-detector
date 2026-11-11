from __future__ import annotations

import typer

app = typer.Typer(help="Voice branch (Team V): audio to Confidence.", no_args_is_help=True)

MODULES = ["preprocess", "acoustic", "emotion", "speaker_norm", "aggregate", "labels", "model"]


@app.callback()
def main() -> None:
    pass


@app.command("modules", help="Print the modules of this package.")
def list_modules() -> None:
    for module in MODULES:
        typer.echo(module)
