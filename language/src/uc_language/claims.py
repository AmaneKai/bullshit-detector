from __future__ import annotations

import re
from collections.abc import Sequence

from uc_core.tables import Claim, Word

from uc_language import config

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


SENTENCE_END = re.compile(r"[.!?]['\")\]]*$")
QUESTION_WORDS = (
    "what",
    "why",
    "how",
    "when",
    "where",
    "who",
    "which",
    "is",
    "are",
    "am",
    "was",
    "were",
    "do",
    "does",
    "did",
    "can",
    "could",
    "should",
    "would",
    "will",
    "has",
    "have",
    "had",
    "isn't",
    "aren't",
    "doesn't",
    "don't",
    "didn't",
    "can't",
)
QUESTION_START = re.compile(rf"^(?:{'|'.join(QUESTION_WORDS)})\b", re.IGNORECASE)
NON_CLAIM = tuple(
    re.compile(pattern, re.IGNORECASE)
    for pattern in (
        r"^(?:i(?: am|'m)? )?(?:do(?: not|n't)(?: really)? (?:know|remember)|"
        r"not (?:totally |really )?sure)[\s.,]*$",
        r"^(?:ok(?:ay)?|so|well|right|yeah|yes|no|alright)\b[\s,.]*$",
        r"^let me (?:think|see|look)\b",
        r"^(?:and )?(?:yeah,? )?(?:that's|that is) (?:it|all)\b[\s.,]*$",
        r"^hold on\b",
    )
)


def is_question(text: str) -> bool:
    return text.endswith("?") and bool(QUESTION_START.match(text))


def is_claim(text: str) -> bool:
    cleaned = strip_fillers(text)
    if is_question(cleaned):
        return False
    if len(tokenize_words(cleaned)) < config.MIN_CLAIM_WORDS:
        return False
    return not any(pattern.search(cleaned) for pattern in NON_CLAIM)


def split_sentences(words: Sequence[Word]) -> list[list[Word]]:
    sentences: list[list[Word]] = []
    current: list[Word] = []
    for word in words:
        current.append(word)
        if SENTENCE_END.search(word.word):
            sentences.append(current)
            current = []
    if current:
        sentences.append(current)
    return sentences


def claims_from_words(clip_id: str, words: Sequence[Word]) -> list[Claim]:
    claims: list[Claim] = []
    for sentence in split_sentences(words):
        text = strip_fillers(" ".join(word.word for word in sentence))
        if not is_claim(text):
            continue
        claims.append(
            Claim(
                claim_id=f"{clip_id}-c{len(claims) + 1:02d}",
                clip_id=clip_id,
                text=text,
                start_s=sentence[0].start_s,
                end_s=sentence[-1].end_s,
            )
        )
    return claims
