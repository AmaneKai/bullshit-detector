"""Path helpers for `data/`, `models/` and `experiments/`. One config defines every location."""

from __future__ import annotations

import os
from pathlib import Path

from uc_core.config import ProjectConfig


def repo_root() -> Path:
    """Return the repository root. `UC_ROOT` overrides the search from the current directory."""
    env = os.environ.get("UC_ROOT")
    if env:
        return Path(env).resolve()
    for parent in [Path.cwd(), *Path.cwd().parents]:
        if (parent / "pyproject.toml").exists() and (parent / "packages").is_dir():
            return parent
    return Path.cwd()


def _dir(env_name: str, default: str) -> Path:
    value = os.environ.get(env_name, default)
    path = Path(value)
    return path if path.is_absolute() else repo_root() / path


def data_dir() -> Path:
    return _dir("UC_DATA_DIR", ProjectConfig().data_dir)


def models_dir() -> Path:
    return _dir("UC_MODELS_DIR", ProjectConfig().models_dir)


def experiments_dir() -> Path:
    return _dir("UC_EXPERIMENTS_DIR", ProjectConfig().experiments_dir)


def configs_dir() -> Path:
    return _dir("UC_CONFIGS_DIR", ProjectConfig().configs_dir)


def raw_dir() -> Path:
    return data_dir() / "raw"


def keys_dir() -> Path:
    return data_dir() / "keys"


def interim_dir() -> Path:
    return data_dir() / "interim"


def labels_dir() -> Path:
    return data_dir() / "labels"


def table_path(name: str, *, directory: Path | None = None, suffix: str = ".parquet") -> Path:
    """Return the default path of a table, for example `data/interim/claims.parquet`."""
    return (directory or interim_dir()) / f"{name}{suffix}"
