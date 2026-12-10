import math

import pandas as pd
import pytest
from uc_language.annotation import (
    annotator_of,
    best_threshold,
    compare_to_human,
    consensus,
    export_sample,
    key_sheet,
    new_claims_only,
    normalize_label,
    pair_agreement,
    read_tagging_sheets,
    sweep_thresholds,
    tagging_sheet,
    tfidf_sweep,
    write_tagging_sheets,
)
from uc_language.nli import AnswerKey, PairScore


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


def sheet_claims() -> tuple[pd.DataFrame, pd.DataFrame]:
    claims = pd.DataFrame(
        {
            "claim_id": ["P01_r1-c02", "P01_r1-c01"],
            "clip_id": ["P01_r1", "P01_r1"],
            "text": ["It loops over the array.", "It prints the highest score."],
        }
    )
    clips = pd.DataFrame({"clip_id": ["P01_r1"], "program_id": ["p1"]})
    return claims, clips


def test_tagging_sheet_orders_claims_and_adds_empty_columns() -> None:
    sheet = tagging_sheet(*sheet_claims())
    assert list(sheet["claim_id"]) == ["P01_r1-c01", "P01_r1-c02"]
    assert set(sheet["program_id"]) == {"p1"}
    assert (sheet[["label", "missing_from_key", "note"]] == "").all().all()


def test_key_sheet_lists_facts_negatives_and_code(tmp_path) -> None:
    (tmp_path / "p1.c").write_text("int main() {}\n")
    key = AnswerKey(program_id="p1", facts=["It prints."], not_in_code=["It does not sort."])
    page = key_sheet({"p1": key}, ["p1", "p1"], tmp_path)
    assert "1. It prints." in page
    assert "- It does not sort." in page
    assert "int main() {}" in page


def test_sheets_round_trip_with_short_labels_and_blanks(tmp_path) -> None:
    sheet = tagging_sheet(*sheet_claims())
    write_tagging_sheets(sheet, ["A1", "A2"], tmp_path)
    first = pd.read_csv(tmp_path / "tags_A1.csv", dtype=str)
    first["label"] = ["s", "U"]
    first["missing_from_key"] = ["", "x"]
    first.to_csv(tmp_path / "tags_A1.csv", index=False)
    second = pd.read_csv(tmp_path / "tags_A2.csv", dtype=str)
    second["label"] = ["supported", ""]
    second.to_csv(tmp_path / "tags_A2.csv", index=False)
    human, missing = read_tagging_sheets(tmp_path)
    assert len(human) == 3
    assert set(human.loc[human["annotator_id"] == "A1", "label"]) == {"supported", "unsupported"}
    assert list(missing.loc[missing["missing"], "claim_id"]) == ["P01_r1-c02"]


def test_second_batch_gets_a_new_sheet_with_only_new_claims(tmp_path) -> None:
    sheet = tagging_sheet(*sheet_claims())
    write_tagging_sheets(sheet.iloc[:1], ["A1"], tmp_path)
    new = new_claims_only(sheet, tmp_path)
    assert list(new["claim_id"]) == list(sheet["claim_id"].iloc[1:])
    [path] = write_tagging_sheets(new, ["A1"], tmp_path)
    assert path.name == "tags_A1_2.csv"
    assert len(pd.read_csv(tmp_path / "tags_A1.csv")) == 1
    assert annotator_of(path) == "A1"


def test_unknown_label_is_rejected() -> None:
    with pytest.raises(ValueError):
        normalize_label("maybe")


def test_pair_agreement_counts_disagreements() -> None:
    human = human_rows(
        ("a", "A1", "supported"),
        ("a", "A2", "supported"),
        ("b", "A1", "supported"),
        ("b", "A2", "unsupported"),
    )
    result = pair_agreement(human, "A1", "A2")
    assert result["percent_agreement"] == 0.5
    assert result["n_disagreements"] == 1.0


def test_tfidf_sweep_scores_word_overlap() -> None:
    keys = {"p1": AnswerKey(program_id="p1", facts=["The loop starts at index one."])}
    claims = pd.DataFrame(
        {
            "claim_id": ["c1", "c2"],
            "program_id": ["p1", "p1"],
            "text": ["The loop starts at index one", "It prints a greeting"],
        }
    )
    human = pd.DataFrame({"claim_id": ["c1", "c2"], "label": ["supported", "unsupported"]})
    rows = tfidf_sweep(claims, keys, human, [0.3]).iloc[0]
    assert rows["similarity_threshold"] == 0.3
    assert rows["accuracy"] == 1.0


def test_best_threshold_picks_highest_kappa() -> None:
    metrics = pd.DataFrame({"t": [0.5, 0.3, 0.1], "kappa": [0.2, 0.6, float("nan")]})
    assert best_threshold(metrics, "t") == 0.3
