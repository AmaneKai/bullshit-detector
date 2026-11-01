"""Typed schemas for every table in the pipeline. `clip_id` joins the tables."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

ClaimLabel = Literal["supported", "unsupported", "contradicted"]
CLAIM_LABELS: tuple[str, ...] = ("supported", "unsupported", "contradicted")


class Row(BaseModel):
    """Base class for one table row. Extra columns are rejected."""

    model_config = ConfigDict(extra="forbid")


class FeatureRow(BaseModel):
    """Base class for tables with feature columns. Extra columns are allowed."""

    model_config = ConfigDict(extra="allow")


class Clip(Row):
    clip_id: str
    participant_id: str = Field(pattern=r"^P\d{2,}$")
    round: Literal[1, 2]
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
