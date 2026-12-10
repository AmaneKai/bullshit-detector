import pytest
from uc_core.tables import Word
from uc_language.claims import (
    claims_from_words,
    is_claim,
    strip_fillers,
    tokenize_words,
    word_error_rate,
)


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


def timed(text: str) -> list[Word]:
    return [
        Word(clip_id="P01-R1", word=token, start_s=i * 0.5, end_s=i * 0.5 + 0.4)
        for i, token in enumerate(text.split())
    ]


def test_each_sentence_becomes_one_claim_with_its_time_span() -> None:
    words = timed("It loops over the list once. It returns the biggest number.")
    claims = claims_from_words("P01-R1", words)
    assert [c.claim_id for c in claims] == ["P01-R1-c01", "P01-R1-c02"]
    assert claims[0].text == "It loops over the list once."
    assert claims[0].start_s == 0.0
    assert claims[1].end_s == words[-1].end_s


def test_questions_admissions_and_short_phrases_are_skipped() -> None:
    assert not is_claim("Does it loop twice?")
    assert not is_claim("I do not know.")
    assert not is_claim("Okay so.")
    assert not is_claim("It loops.")


def test_real_questions_are_skipped() -> None:
    assert not is_claim("What does the tilde do?")
    assert not is_claim("Is that an array?")
    assert not is_claim("Doesn't it use a loop?")


def test_statements_that_end_in_a_question_mark_are_kept() -> None:
    assert is_claim("It shifts right by one?")
    assert is_claim("Maybe it uses modulo?")
    assert is_claim("So it loops eight times?")


def test_a_hedged_claim_with_a_question_mark_reaches_the_claims_table() -> None:
    claims = claims_from_words("c", timed("Maybe it uses modulo? Then it prints the value."))
    assert [c.text for c in claims] == ["Maybe it uses modulo?", "Then it prints the value."]


def test_fillers_are_removed_and_hedged_claims_are_kept() -> None:
    assert is_claim("Um, I think it stops at 99999, but I am not sure.")
    claims = claims_from_words("c", timed("Um, it stops at the sentinel value."))
    assert claims[0].text == "it stops at the sentinel value."


def test_text_without_final_punctuation_is_still_one_sentence() -> None:
    assert len(claims_from_words("c", timed("it ends the loop at nine"))) == 1


def test_sign_offs_and_stalling_are_not_claims() -> None:
    assert not is_claim("And yeah, that's it.")
    assert not is_claim("Hold on, I forgot I lost the pencil.")
    assert is_claim("That is all the loop does with each element.")
