from __future__ import annotations

from pydantic import BaseModel

SAMPLE_RATE_HZ = 16000
DEFAULT_SEED = 0
TABLE_FORMAT = "parquet"


class ProjectConfig(BaseModel):
    data_dir: str = "data"
    models_dir: str = "models"
    experiments_dir: str = "experiments"
    configs_dir: str = "configs"
