"""Command line interface of `uc_study`: run experiments and compare runs."""

from __future__ import annotations

from pathlib import Path

import typer

from uc_study.report import collect_metrics
from uc_study.run import run_experiment

app = typer.Typer(
    help="Fusion, ablations, reports and the experiment runner.", no_args_is_help=True
)


@app.command("run")
def run(
    config: Path, no_exec: bool = typer.Option(False, help="Record the run but skip the stage.")
):
    """Run the stage named in CONFIG and write experiments/<date>-<name>/."""
    run_dir = run_experiment(config, execute=not no_exec)
    typer.echo(f"wrote {run_dir}")


@app.command("report")
def report(experiments: Path) -> None:
    """Compare the metrics of every run folder in EXPERIMENTS."""
    typer.echo(collect_metrics(experiments).to_string(index=False))
