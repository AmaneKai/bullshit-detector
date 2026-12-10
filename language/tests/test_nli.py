from pathlib import Path

import pandas as pd
import pytest
from uc_core.common import InvalidKeyError
from uc_language.nli import (
    PairScore,
    decide,
    label_by_threshold,
    load_key,
    load_keys,
    pair_scores,
    tfidf_support_scores,
    unsupported_levels,
)

FIXTURES = Path(__file__).parent / "fixtures"


def test_key_loads_from_the_fixture() -> None:
    key = load_key(FIXTURES / "rainfall.yaml")
    assert key.program_id == "rainfall"
    assert len(key.facts) == 2


def test_load_keys_indexes_by_program_id() -> None:
    assert set(load_keys(FIXTURES)) == {"rainfall"}


def test_file_name_must_match_program_id(tmp_path) -> None:
    (tmp_path / "other.yaml").write_text("program_id: rainfall\nfacts: [It loops once.]\n")
    with pytest.raises(InvalidKeyError):
        load_key(tmp_path / "other.yaml")


@pytest.mark.parametrize("body", ["program_id: p\nfacts: []\n", "program_id: p\nfacts: ['  ']\n"])
def test_empty_or_blank_facts_are_rejected(tmp_path, body) -> None:
    (tmp_path / "p.yaml").write_text(body)
    with pytest.raises(InvalidKeyError):
        load_key(tmp_path / "p.yaml")


class FakeScorer:
    def __init__(self, table: dict[tuple[str, str], tuple[float, float, float]]) -> None:
        self.table = table

    def probabilities(self, premise: str, hypothesis: str) -> dict[str, float]:
        e, n, c = self.table[(premise, hypothesis)]
        return {"entailment": e, "neutral": n, "contradiction": c}


def test_pair_scores_runs_once_per_fact() -> None:
    scorer = FakeScorer({("f1", "claim"): (0.9, 0.05, 0.05), ("f2", "claim"): (0.1, 0.8, 0.1)})
    scores = pair_scores(scorer, "claim", ["f1", "f2"], join_facts=False)
    assert [s.p_entail for s in scores] == [0.9, 0.1]


def test_margin_is_entail_minus_contra() -> None:
    assert PairScore(0.7, 0.2, 0.1).margin == pytest.approx(0.6)


def test_label_is_supported_when_any_fact_entails() -> None:
    scores = [PairScore(0.1, 0.8, 0.1), PairScore(0.8, 0.1, 0.1)]
    assert decide("c1", scores).label == "supported"


def test_label_is_contradicted_when_no_fact_supports_and_one_conflicts() -> None:
    scores = [PairScore(0.1, 0.8, 0.1), PairScore(0.02, 0.18, 0.8)]
    assert decide("c1", scores).label == "contradicted"


def test_not_in_code_rule_can_be_switched_off() -> None:
    key_fact = PairScore(0.9, 0.05, 0.05)
    negative = PairScore(0.01, 0.01, 0.98, from_not_in_code=True)
    assert decide("c1", [key_fact, negative]).label == "contradicted"
    assert decide("c1", [key_fact, negative], use_not_in_code=False).label == "supported"


def test_label_is_unsupported_when_the_key_is_silent() -> None:
    assert decide("c1", [PairScore(0.01, 0.98, 0.01)]).label == "unsupported"


def test_lower_threshold_supports_more_claims() -> None:
    scores = [PairScore(0.29, 0.69, 0.02)]
    assert decide("c1", scores, entailment_threshold=0.5).label == "unsupported"
    assert decide("c1", scores, entailment_threshold=0.2).label == "supported"


def test_claim_without_facts_is_rejected() -> None:
    with pytest.raises(ValueError):
        decide("c1", [])


def test_not_in_code_fact_overrides_support() -> None:
    scores = [PairScore(0.9, 0.05, 0.05), PairScore(0.01, 0.04, 0.95, from_not_in_code=True)]
    assert decide("c1", scores).label == "contradicted"


def test_weak_not_in_code_conflict_does_not_override_support() -> None:
    scores = [PairScore(0.9, 0.05, 0.05), PairScore(0.2, 0.2, 0.6, from_not_in_code=True)]
    assert decide("c1", scores).label == "supported"


def test_not_in_code_alone_cannot_support_a_claim() -> None:
    scores = [PairScore(0.01, 0.98, 0.01), PairScore(0.95, 0.04, 0.01, from_not_in_code=True)]
    assert decide("c1", scores).label == "unsupported"


def test_pair_scores_adds_the_joined_key_for_compound_claims() -> None:
    joined = "f1 f2"
    scorer = FakeScorer(
        {
            ("f1", "claim"): (0.1, 0.8, 0.1),
            ("f2", "claim"): (0.1, 0.8, 0.1),
            (joined, "claim"): (0.9, 0.05, 0.05),
        }
    )
    scores = pair_scores(scorer, "claim", ["f1", "f2"])
    assert len(scores) == 3
    assert decide("c1", scores).label == "supported"
    assert len(pair_scores(scorer, "claim", ["f1", "f2"], join_facts=False)) == 2


def test_pair_scores_marks_not_in_code_scores() -> None:
    scorer = FakeScorer({("f1", "claim"): (0.9, 0.05, 0.05), ("n1", "claim"): (0.01, 0.04, 0.95)})
    scores = pair_scores(scorer, "claim", ["f1"], ["n1"])
    assert [s.from_not_in_code for s in scores] == [False, True]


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


def test_level_is_the_share_of_claims_not_supported() -> None:
    claims = pd.DataFrame({"claim_id": ["a", "b", "c", "d"], "clip_id": ["x", "x", "x", "y"]})
    labels = pd.DataFrame(
        {
            "claim_id": ["a", "b", "c", "d"],
            "label": ["supported", "unsupported", "contradicted", "supported"],
        }
    )
    table = unsupported_levels(claims, labels).set_index("clip_id")
    assert table.loc["x", "unsupported_level"] == pytest.approx(2 / 3)
    assert table.loc["x", "n_claims"] == 3
    assert table.loc["y", "unsupported_level"] == 0.0


def test_a_claim_without_a_label_is_rejected() -> None:
    claims = pd.DataFrame({"claim_id": ["a"], "clip_id": ["x"]})
    with pytest.raises(ValueError):
        unsupported_levels(claims, pd.DataFrame({"claim_id": [], "label": []}))


def test_cached_scorer_loads_the_model_only_for_new_pairs(tmp_path) -> None:
    from uc_language.nli import CachedScorer

    calls = []

    class Counting:
        def probabilities(self, premise: str, hypothesis: str) -> dict[str, float]:
            calls.append((premise, hypothesis))
            return {"entailment": 0.7, "neutral": 0.2, "contradiction": 0.1}

    path = tmp_path / "scores.json"
    first = CachedScorer(Counting, path, "m")
    first.probabilities("fact", "claim")
    first.save()
    again = CachedScorer(lambda: pytest.fail("the model must not load"), path, "m")
    assert again.probabilities("fact", "claim")["entailment"] == 0.7
    assert len(calls) == 1
    assert CachedScorer(Counting, path, "other-model").probabilities("fact", "claim")
    assert len(calls) == 2
