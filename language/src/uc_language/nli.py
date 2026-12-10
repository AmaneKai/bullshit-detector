from __future__ import annotations

import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

import numpy as np
import pandas as pd
import yaml
from pydantic import BaseModel, ValidationError, field_validator
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from uc_core import common
from uc_core.common import InvalidKeyError, PipelineError
from uc_core.tables import CONTRADICTED, SUPPORTED, UNSUPPORTED, ClaimLabel, ClaimNli

from uc_language import config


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


@dataclass(frozen=True)
class PairScore:
    p_entail: float
    p_neutral: float
    p_contra: float
    from_not_in_code: bool = False

    @property
    def margin(self) -> float:
        return self.p_entail - self.p_contra


class Scorer(Protocol):
    def probabilities(self, premise: str, hypothesis: str) -> Mapping[str, float]: ...


class NliChecker:
    def __init__(self, model_name: str = config.NLI_MODEL) -> None:
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        cache = str(common.models_dir() / "huggingface")
        self._torch = torch
        self._tokenizer = AutoTokenizer.from_pretrained(model_name, cache_dir=cache)
        self._model = AutoModelForSequenceClassification.from_pretrained(
            model_name, cache_dir=cache
        ).eval()
        self.labels = [
            self._model.config.id2label[index].lower()
            for index in range(self._model.config.num_labels)
        ]
        required = {config.ENTAILMENT_LABEL, config.NEUTRAL_LABEL, config.CONTRADICTION_LABEL}
        if not required <= set(self.labels):
            raise PipelineError(f"{model_name} lacks the labels {sorted(required)}: {self.labels}")

    def probabilities(self, premise: str, hypothesis: str) -> dict[str, float]:
        if not premise.strip() or not hypothesis.strip():
            raise ValueError("premise and hypothesis must not be empty")
        encoded = self._tokenizer(premise, hypothesis, return_tensors="pt", truncation=True)
        with self._torch.no_grad():
            scores = self._torch.softmax(self._model(**encoded).logits, dim=-1)[0]
        return dict(zip(self.labels, scores.tolist(), strict=True))


class CachedScorer:
    """Remember every NLI result on disk, so a rerun only scores new pairs.

    The model loads only when a pair is missing from the cache.
    """

    SAVE_EVERY = 50

    def __init__(self, factory: Callable[[], Scorer], path: Path, model_name: str) -> None:
        self._factory, self._scorer, self.path, self.model_name = factory, None, path, model_name
        payload = json.loads(path.read_text()) if path.is_file() else {}
        self._scores: dict[str, dict[str, float]] = (
            payload.get("scores", {}) if payload.get("model") == model_name else {}
        )
        self._unsaved = 0

    def probabilities(self, premise: str, hypothesis: str) -> Mapping[str, float]:
        key = f"{premise}\u241f{hypothesis}"
        if key not in self._scores:
            if self._scorer is None:
                self._scorer = self._factory()
            self._scores[key] = dict(self._scorer.probabilities(premise, hypothesis))
            self._unsaved += 1
            if self._unsaved >= self.SAVE_EVERY:
                self.save()
        return self._scores[key]

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.path.write_text(json.dumps({"model": self.model_name, "scores": self._scores}))
        self._unsaved = 0


def score_pair(scorer: Scorer, premise: str, claim: str, from_not_in_code: bool) -> PairScore:
    probabilities = scorer.probabilities(premise, claim)
    return PairScore(
        p_entail=probabilities[config.ENTAILMENT_LABEL],
        p_neutral=probabilities[config.NEUTRAL_LABEL],
        p_contra=probabilities[config.CONTRADICTION_LABEL],
        from_not_in_code=from_not_in_code,
    )


def pair_scores(
    scorer: Scorer,
    claim: str,
    facts: Sequence[str],
    not_in_code: Sequence[str] = (),
    join_facts: bool = config.JOIN_FACTS,
) -> list[PairScore]:
    premises = list(facts)
    if join_facts and len(facts) > 1:
        premises.append(" ".join(facts))
    return [
        *(score_pair(scorer, premise, claim, False) for premise in premises),
        *(score_pair(scorer, fact, claim, True) for fact in not_in_code),
    ]


def decide(
    claim_id: str,
    scores: Sequence[PairScore],
    entailment_threshold: float = config.ENTAILMENT_THRESHOLD,
    contradiction_threshold: float = config.CONTRADICTION_THRESHOLD,
    not_in_code_threshold: float = config.NOT_IN_CODE_THRESHOLD,
    use_not_in_code: bool = True,
) -> ClaimNli:
    if not use_not_in_code:
        scores = [score for score in scores if not score.from_not_in_code]
    key_scores = [score for score in scores if not score.from_not_in_code]
    negative_scores = [score for score in scores if score.from_not_in_code]
    if not key_scores:
        raise ValueError(f"claim {claim_id} has no key facts to compare with")
    best_entail = max(key_scores, key=lambda score: score.p_entail)
    best_contra = max(scores, key=lambda score: score.p_contra)
    worst_negative = max(negative_scores, key=lambda score: score.p_contra, default=None)
    label: ClaimLabel
    if worst_negative and worst_negative.p_contra >= not_in_code_threshold:
        label, deciding_fact = CONTRADICTED, worst_negative
    elif best_entail.p_entail >= entailment_threshold:
        label, deciding_fact = SUPPORTED, best_entail
    elif best_contra.p_contra >= contradiction_threshold:
        label, deciding_fact = CONTRADICTED, best_contra
    else:
        label, deciding_fact = UNSUPPORTED, best_entail
    return ClaimNli(
        claim_id=claim_id,
        label=label,
        p_entail=deciding_fact.p_entail,
        p_neutral=deciding_fact.p_neutral,
        p_contra=deciding_fact.p_contra,
    )


def tfidf_support_scores(claims: Sequence[str], facts: Sequence[str]) -> np.ndarray:
    if not claims:
        raise ValueError("no claims were provided")
    if not facts or any(not fact.strip() for fact in facts):
        raise ValueError("the key needs at least one non-empty fact")
    vectorizer = TfidfVectorizer(ngram_range=(1, 2), stop_words="english")
    matrix = vectorizer.fit_transform([*facts, *claims])
    return cosine_similarity(matrix[len(facts) :], matrix[: len(facts)]).max(axis=1)


def label_by_threshold(scores: Sequence[float], threshold: float) -> list[str]:
    return [SUPPORTED if score >= threshold else UNSUPPORTED for score in scores]


def unsupported_levels(claims: pd.DataFrame, labels: pd.DataFrame) -> pd.DataFrame:
    merged = claims[["claim_id", "clip_id"]].merge(labels[["claim_id", "label"]], on="claim_id")
    if len(merged) != len(claims):
        missing = sorted(set(claims["claim_id"]) - set(merged["claim_id"]))
        raise ValueError(f"claims without a label: {missing}")
    grouped = merged.groupby("clip_id")["label"]
    table = pd.DataFrame(
        {
            "n_claims": grouped.size(),
            "unsupported_level": grouped.apply(lambda s: float((s != SUPPORTED).mean())),
        }
    )
    return table.reset_index()
