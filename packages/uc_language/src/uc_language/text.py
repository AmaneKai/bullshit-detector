from __future__ import annotations

import re

WORD = re.compile(r"[a-z']+")
FILLER_WITH_PUNCTUATION = re.compile(r"\b(?:um+|uh+|hmm+|er+)\b[,.]?", re.IGNORECASE)
WHITESPACE_RUN = re.compile(r"\s+")


def normalize_whitespace(text: str) -> str:
    return WHITESPACE_RUN.sub(" ", text).strip()


def strip_fillers(text: str) -> str:
    return normalize_whitespace(FILLER_WITH_PUNCTUATION.sub("", text))


def tokenize_words(text: str) -> list[str]:
    return WORD.findall(text.lower())


def word_error_rate(reference: str, hypothesis: str) -> float:
    reference_words = tokenize_words(reference)
    if not reference_words:
        raise ValueError("reference text has no words")
    hypothesis_words = tokenize_words(hypothesis)
    distances = list(range(len(hypothesis_words) + 1))
    for row, reference_word in enumerate(reference_words, start=1):
        diagonal, distances[0] = distances[0], row
        for column, hypothesis_word in enumerate(hypothesis_words, start=1):
            substitution = diagonal + (reference_word != hypothesis_word)
            diagonal = distances[column]
            distances[column] = min(distances[column] + 1, distances[column - 1] + 1, substitution)
    return distances[-1] / len(reference_words)
