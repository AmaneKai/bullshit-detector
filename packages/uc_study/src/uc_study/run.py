"""Read a config. Run stages. Write `experiments/<run_id>/`."""

from __future__ import annotations

import shutil
import subprocess
from datetime import date
from pathlib import Path

import yaml
from uc_core import paths
from uc_core.run_meta import environment_text, git_revision, set_seed, write_json


def load_config(path: Path) -> dict:
    config = yaml.safe_load(path.read_text())
    for key in ("name", "seed", "stage"):
        if key not in config:
            raise ValueError(f"config {path} lacks the key '{key}'")
    return config


def stage_command(stage: str, config_path: Path, out_dir: Path) -> list[str]:
    """Map a stage such as `language.nli` to the CLI command of its package."""
    package, _, module = stage.partition(".")
    return [f"uc-{package}", module, "--config", str(config_path), "--out", str(out_dir)]


def run_experiment(config_path: Path, *, execute: bool = True) -> Path:
    """Create the run folder and record the config, seed, code version and environment.

    The runner calls the stage through its package CLI. It records the exit code in `metrics.json`.
    """
    config = load_config(config_path)
    set_seed(int(config["seed"]))
    run_dir = paths.experiments_dir() / f"{date.today().isoformat()}-{config['name']}"
    if run_dir.exists():
        raise FileExistsError(f"run folder exists and is never edited: {run_dir}")
    run_dir.mkdir(parents=True)
    (run_dir / "outputs").mkdir()
    shutil.copy(config_path, run_dir / "config.yaml")
    (run_dir / "environment.txt").write_text(environment_text())
    (run_dir / "git_revision.txt").write_text(git_revision() + "\n")
    metrics: dict = {"stage": config["stage"], "seed": config["seed"]}
    if execute:
        result = subprocess.run(
            stage_command(config["stage"], run_dir / "config.yaml", run_dir / "outputs"),
            capture_output=True,
            text=True,
        )
        metrics["exit_code"] = result.returncode
        if result.returncode != 0:
            metrics["error"] = result.stderr.strip()[-500:]
    write_json(run_dir / "metrics.json", metrics)
    return run_dir
