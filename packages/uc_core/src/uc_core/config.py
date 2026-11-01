"""Shared constants and the one project configuration.

Package-specific settings live in their own packages.
"""

from __future__ import annotations

from pydantic import BaseModel

SAMPLE_RATE_HZ = 16000
DEFAULT_SEED = 0
TABLE_FORMAT = "parquet"  # open decision: parquet or csv


class ProjectConfig(BaseModel):
    """Directory names relative to the repository root. Environment variables override them."""

    data_dir: str = "data"
    models_dir: str = "models"
    experiments_dir: str = "experiments"
    configs_dir: str = "configs"
