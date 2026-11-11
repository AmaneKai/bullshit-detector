import pytest
from uc_language.baseline import label_by_threshold, tfidf_support_scores

FACTS = ["It stops reading when the sentinel value appears.", "Later values are not counted."]


def test_claim_that_repeats_a_fact_scores_higher_than_an_unrelated_claim() -> None:
    scores = tfidf_support_scores(
        ["It stops reading at the sentinel value.", "It sorts the list by date."], FACTS
    )
    assert scores[0] > scores[1]


def test_empty_inputs_are_rejected() -> None:
    with pytest.raises(ValueError):
        tfidf_support_scores([], FACTS)
    with pytest.raises(ValueError):
        tfidf_support_scores(["a claim here"], [" "])


def test_threshold_labels() -> None:
    assert label_by_threshold([0.1, 0.5], 0.5) == ["unsupported", "supported"]
