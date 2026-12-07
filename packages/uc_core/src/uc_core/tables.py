from __future__ import annotations

from pathlib import Path
from typing import Literal

import pandas as pd
from pydantic import BaseModel, ConfigDict, Field

ClaimLabel = Literal["supported", "unsupported", "contradicted"]
SUPPORTED: ClaimLabel = "supported"
UNSUPPORTED: ClaimLabel = "unsupported"
CONTRADICTED: ClaimLabel = "contradicted"
CLAIM_LABELS: tuple[ClaimLabel, ...] = (SUPPORTED, UNSUPPORTED, CONTRADICTED)


class Row(BaseModel):
    model_config = ConfigDict(extra="forbid")


class FeatureRow(BaseModel):
    model_config = ConfigDict(extra="allow")


class Clip(Row):
    clip_id: str
    participant_id: str = Field(pattern=r"^P\d{2,}$")
    round: int = Field(ge=1)
    program_id: str
    audio_path: str
    duration_s: float = Field(ge=0)


class Word(Row):
    clip_id: str
    word: str
    start_s: float = Field(ge=0)
    end_s: float = Field(ge=0)


class Claim(Row):
    claim_id: str
    clip_id: str
    text: str
    start_s: float = Field(ge=0)
    end_s: float = Field(ge=0)


class ClaimNli(Row):
    claim_id: str
    label: ClaimLabel
    p_entail: float = Field(ge=0, le=1)
    p_neutral: float = Field(ge=0, le=1)
    p_contra: float = Field(ge=0, le=1)


class ClaimHuman(Row):
    claim_id: str
    annotator_id: str
    label: ClaimLabel


class Unsupported(Row):
    clip_id: str
    n_claims: int = Field(ge=0)
    unsupported_level: float = Field(ge=0, le=1)


class Window(FeatureRow):
    clip_id: str
    window_idx: int = Field(ge=0)


class ClipFeatures(FeatureRow):
    clip_id: str


class Rating(Row):
    clip_id: str
    rater_id: str
    score_1_5: int = Field(ge=1, le=5)


class Confidence(Row):
    clip_id: str
    fold: str
    confidence_pred: float = Field(ge=0, le=1)
    confidence_label: float = Field(ge=0, le=1)


class Score(Row):
    clip_id: str
    confidence: float = Field(ge=0, le=1)
    unsupported_level: float = Field(ge=0, le=1)
    bullshit_score: float = Field(ge=0, le=1)


TABLES: dict[str, type[BaseModel]] = {
    "clips": Clip,
    "words": Word,
    "claims": Claim,
    "claim_nli": ClaimNli,
    "claim_human": ClaimHuman,
    "unsupported": Unsupported,
    "windows": Window,
    "clip_features": ClipFeatures,
    "ratings": Rating,
    "confidence": Confidence,
    "scores": Score,
}


def validate_table(df: pd.DataFrame, table: str) -> pd.DataFrame:
    model = TABLES[table]
    missing = [
        name
        for name, field in model.model_fields.items()
        if field.is_required() and name not in df.columns
    ]
    if missing:
        raise ValueError(f"table '{table}' lacks columns: {missing}")
    for idx, record in enumerate(df.to_dict(orient="records")):
        try:
            model.model_validate(record)
        except ValueError as err:
            raise ValueError(f"table '{table}', row {idx}: {err}") from err
    return df


def write_table(df: pd.DataFrame, path: Path | str, table: str | None = None) -> Path:
    path = Path(path)
    if table is not None:
        validate_table(df, table)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".parquet":
        df.to_parquet(path, index=False)
    elif path.suffix == ".csv":
        df.to_csv(path, index=False)
    else:
        raise ValueError(f"unsupported table format: {path.suffix}")
    return path


def read_table(path: Path | str, table: str | None = None) -> pd.DataFrame:
    path = Path(path)
    if path.suffix == ".parquet":
        df = pd.read_parquet(path)
    elif path.suffix == ".csv":
        df = pd.read_csv(path)
    else:
        raise ValueError(f"unsupported table format: {path.suffix}")
    if table is not None:
        validate_table(df, table)
    return df
