import pytest
from uc_language.nli import PairScore, decide, pair_scores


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
