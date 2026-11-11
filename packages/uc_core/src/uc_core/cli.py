from __future__ import annotations

import typer

from uc_core import paths
from uc_core.schemas import TABLES

app = typer.Typer(help="Shared paths and table contracts.", no_args_is_help=True)


@app.command("paths", help="Print the resolved data, models and experiments directories.")
def show_paths() -> None:
    for name in ("data_dir", "models_dir", "experiments_dir", "configs_dir"):
        typer.echo(f"{name}: {getattr(paths, name)()}")


@app.command("tables", help="Print each table and its columns.")
def show_tables() -> None:
    for name, model in TABLES.items():
        typer.echo(f"{name}: {', '.join(model.model_fields)}")
