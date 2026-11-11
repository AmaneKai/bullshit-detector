from __future__ import annotations

from collections.abc import Sequence

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from uc_core.schemas import SUPPORTED, UNSUPPORTED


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
