import pytest
from uc_language.text import strip_fillers, tokenize_words, word_error_rate


def test_fillers_are_removed_with_trailing_punctuation() -> None:
    assert strip_fillers("Um, it is, uh, a loop") == "it is, a loop"


def test_tokenize_lowercases_and_keeps_apostrophes() -> None:
    assert tokenize_words("It's a Loop!") == ["it's", "a", "loop"]


def test_word_error_rate_is_zero_for_identical_text() -> None:
    assert word_error_rate("it stops here", "It stops here.") == 0.0


def test_word_error_rate_counts_one_substitution_in_four_words() -> None:
    assert word_error_rate("it stops at nine", "it skips at nine") == pytest.approx(0.25)


def test_word_error_rate_rejects_empty_reference() -> None:
    with pytest.raises(ValueError):
        word_error_rate("", "anything")
