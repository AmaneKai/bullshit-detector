from __future__ import annotations

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Protocol

from uc_core import paths
from uc_core.errors import PipelineError
from uc_core.schemas import CONTRADICTED, SUPPORTED, UNSUPPORTED, ClaimLabel, ClaimNli

from uc_language import config


@dataclass(frozen=True)
class PairScore:
    p_entail: float
    p_neutral: float
    p_contra: float

    @property
    def margin(self) -> float:
        return self.p_entail - self.p_contra


class Scorer(Protocol):
    def probabilities(self, premise: str, hypothesis: str) -> Mapping[str, float]: ...


class NliChecker:
    def __init__(self, model_name: str = config.NLI_MODEL) -> None:
        import torch
        from transformers import AutoModelForSequenceClassification, AutoTokenizer

        cache = str(paths.models_dir() / "huggingface")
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


def pair_scores(scorer: Scorer, claim: str, facts: Sequence[str]) -> list[PairScore]:
    scores = []
    for fact in facts:
        probabilities = scorer.probabilities(fact, claim)
        scores.append(
            PairScore(
                p_entail=probabilities[config.ENTAILMENT_LABEL],
                p_neutral=probabilities[config.NEUTRAL_LABEL],
                p_contra=probabilities[config.CONTRADICTION_LABEL],
            )
        )
    return scores


def decide(
    claim_id: str,
    scores: Sequence[PairScore],
    entailment_threshold: float = config.ENTAILMENT_THRESHOLD,
    contradiction_threshold: float = config.CONTRADICTION_THRESHOLD,
) -> ClaimNli:
    if not scores:
        raise ValueError(f"claim {claim_id} has no key facts to compare with")
    best_entail = max(scores, key=lambda score: score.p_entail)
    best_contra = max(scores, key=lambda score: score.p_contra)
    label: ClaimLabel
    if best_entail.p_entail >= entailment_threshold:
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
