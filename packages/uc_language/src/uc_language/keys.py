from __future__ import annotations

from pathlib import Path

import yaml
from pydantic import BaseModel, ValidationError, field_validator
from uc_core.errors import InvalidKeyError


class AnswerKey(BaseModel):
    program_id: str
    facts: list[str]
    not_in_code: list[str] = []

    @field_validator("facts")
    @classmethod
    def _facts_not_empty(cls, facts: list[str]) -> list[str]:
        if not facts:
            raise ValueError("an answer key needs at least one fact")
        return facts

    @field_validator("facts", "not_in_code")
    @classmethod
    def _no_blank_lines(cls, lines: list[str]) -> list[str]:
        if any(not line.strip() for line in lines):
            raise ValueError("a fact is blank")
        return [line.strip() for line in lines]


def load_key(path: Path) -> AnswerKey:
    try:
        key = AnswerKey.model_validate(yaml.safe_load(path.read_text()))
    except (OSError, yaml.YAMLError, ValidationError) as error:
        raise InvalidKeyError(f"cannot read answer key {path}: {error}") from error
    if key.program_id != path.stem:
        raise InvalidKeyError(f"{path.name}: program_id '{key.program_id}' differs from file name")
    return key


def load_keys(directory: Path) -> dict[str, AnswerKey]:
    return {key.program_id: key for key in map(load_key, sorted(directory.glob("*.yaml")))}
