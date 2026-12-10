from __future__ import annotations

import os
from pathlib import Path

from pydantic import BaseModel

SAMPLE_RATE_HZ = 16000


class ProjectConfig(BaseModel):
    data_dir: str = "data"
    models_dir: str = "models"


class PipelineError(Exception):
    pass


class InvalidAudioError(PipelineError):
    pass


class TranscriptionError(PipelineError):
    pass


class CacheError(PipelineError):
    pass


class InvalidKeyError(PipelineError):
    pass


def repo_root() -> Path:
    env = os.environ.get("UC_ROOT")
    if env:
        return Path(env).resolve()
    for parent in [Path.cwd(), *Path.cwd().parents]:
        if (parent / "pyproject.toml").exists() and (parent / "packages").is_dir():
            return parent
    return Path.cwd()


def resolve(path: str | Path) -> Path:
    path = Path(path)
    return path if path.is_absolute() else repo_root() / path


def _dir(env_name: str, default: str) -> Path:
    value = os.environ.get(env_name, default)
    path = Path(value)
    return path if path.is_absolute() else repo_root() / path


def data_dir() -> Path:
    return _dir("UC_DATA_DIR", ProjectConfig().data_dir)


def models_dir() -> Path:
    return _dir("UC_MODELS_DIR", ProjectConfig().models_dir)


def interim_dir() -> Path:
    return data_dir() / "interim"
