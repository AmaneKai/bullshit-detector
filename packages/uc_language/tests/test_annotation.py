import math

import pandas as pd
import pytest
from uc_language.annotation import compare_to_human, consensus, export_sample, sweep_thresholds
from uc_language.nli import PairScore


def human_rows(*rows: tuple[str, str, str]) -> pd.DataFrame:
    return pd.DataFrame(rows, columns=["claim_id", "annotator_id", "label"])


def test_consensus_takes_the_majority_and_lists_ties_and_single_tags() -> None:
    human = human_rows(
        ("a", "A1", "supported"),
        ("a", "A2", "supported"),
        ("a", "A3", "unsupported"),
        ("b", "A1", "supported"),
        ("b", "A2", "unsupported"),
        ("c", "A1", "supported"),
    )
    table, pending = consensus(human)
    assert dict(zip(table["claim_id"], table["label"], strict=True)) == {"a": "supported"}
    assert pending == ["b", "c"]


def test_perfect_agreement_scores_one() -> None:
    labels = pd.DataFrame(
        {"claim_id": ["a", "b", "c"], "label": ["supported", "unsupported", "contradicted"]}
    )
    result = compare_to_human(labels, labels)
    assert result["accuracy"] == 1.0
    assert result["binary_accuracy"] == 1.0
    assert result["false_unsupported_rate"] == 0.0


def test_false_unsupported_rate_counts_supported_claims_that_nli_rejected() -> None:
    nli = pd.DataFrame(
        {
            "claim_id": list("abcd"),
            "label": ["supported", "unsupported", "unsupported", "unsupported"],
        }
    )
    human = pd.DataFrame(
        {"claim_id": list("abcd"), "label": ["supported", "supported", "supported", "unsupported"]}
    )
    result = compare_to_human(nli, human)
    assert result["false_unsupported_rate"] == pytest.approx(2 / 3)
    assert result["false_supported_rate"] == 0.0


@pytest.mark.filterwarnings("ignore")
def test_rates_are_nan_when_a_class_is_missing() -> None:
    both = pd.DataFrame({"claim_id": ["a"], "label": ["supported"]})
    assert math.isnan(compare_to_human(both, both)["false_supported_rate"])


def test_no_shared_claims_is_an_error() -> None:
    a = pd.DataFrame({"claim_id": ["a"], "label": ["supported"]})
    b = pd.DataFrame({"claim_id": ["b"], "label": ["supported"]})
    with pytest.raises(ValueError):
        compare_to_human(a, b)


def test_sweep_reuses_one_nli_run_for_every_threshold() -> None:
    scores = {
        "a": [PairScore(0.9, 0.05, 0.05)],
        "b": [PairScore(0.29, 0.69, 0.02)],
        "c": [PairScore(0.01, 0.98, 0.01)],
    }
    human = pd.DataFrame(
        {"claim_id": list("abc"), "label": ["supported", "supported", "unsupported"]}
    )
    metrics, tables = sweep_thresholds(scores, human, [0.5, 0.2])
    rows = metrics.set_index("entailment_threshold")
    assert rows.loc[0.5, "false_unsupported_rate"] == 0.5
    assert rows.loc[0.2, "false_unsupported_rate"] == 0.0
    assert set(tables) == {0.5, 0.2}


def test_export_sample_hides_the_nli_result_and_leaves_the_label_empty(tmp_path) -> None:
    claims = pd.DataFrame(
        {
            "claim_id": ["a", "b", "c"],
            "clip_id": ["x"] * 3,
            "text": ["one", "two", "three"],
            "start_s": [0.0] * 3,
            "end_s": [1.0] * 3,
        }
    )
    sheet = export_sample(claims, n=2, seed=0, path=tmp_path / "tag.csv")
    assert list(sheet.columns) == ["claim_id", "clip_id", "text", "label"]
    assert len(sheet) == 2
    assert (sheet["label"] == "").all()
