"""Command line interface of `uc_core`: shows paths and the table contracts."""

from __future__ import annotations

import typer

from uc_core import paths
from uc_core.schemas import TABLES

app = typer.Typer(help="Shared paths and table contracts.", no_args_is_help=True)


@app.command("paths")
def show_paths() -> None:
    """Print the resolved data, models and experiments directories."""
    for name in ("data_dir", "models_dir", "experiments_dir", "configs_dir"):
        typer.echo(f"{name}: {getattr(paths, name)()}")


@app.command("tables")
def show_tables() -> None:
    """Print each table and its columns."""
    for name, model in TABLES.items():
        typer.echo(f"{name}: {', '.join(model.model_fields)}")
