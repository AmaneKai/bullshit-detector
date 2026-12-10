import pandas as pd
import pytest
from uc_core.scoring import accuracy, cohen_kappa, compute_scores, f1_per_class
from uc_core.tables import TABLES, read_table, write_table


def test_all_contract_tables_exist() -> None:
    assert set(TABLES) == {
        "clips",
        "words",
        "claims",
        "claim_nli",
        "claim_human",
        "unsupported",
        "confidence",
        "scores",
    }


def test_round_trip_csv_and_parquet(tmp_path) -> None:
    df = pd.DataFrame({"clip_id": ["c1"], "n_claims": [9], "unsupported_level": [0.5]})
    for suffix in (".csv", ".parquet"):
        path = write_table(df, tmp_path / f"unsupported{suffix}", table="unsupported")
        assert read_table(path, table="unsupported").equals(df)


def test_invalid_row_is_rejected(tmp_path) -> None:
    df = pd.DataFrame({"clip_id": ["c1"], "n_claims": [9], "unsupported_level": [1.5]})
    with pytest.raises(ValueError):
        write_table(df, tmp_path / "unsupported.csv", table="unsupported")


def test_metrics() -> None:
    f1 = f1_per_class(["a", "b"], ["a", "a"], ["a", "b"])
    assert f1["b"] == 0.0 and f1["a"] > 0


def test_accuracy_and_nominal_kappa() -> None:
    labels = ["supported", "unsupported", "contradicted", "supported"]
    assert accuracy(labels, labels) == 1.0
    assert cohen_kappa(labels, labels) == 1.0
    assert accuracy(["a", "b"], ["a", "a"]) == 0.5


def test_bullshit_score_is_product() -> None:
    conf = pd.DataFrame({"clip_id": ["a", "b"], "confidence_pred": [0.8, 0.5]})
    uns = pd.DataFrame({"clip_id": ["a"], "unsupported_level": [0.5]})
    scores = compute_scores(conf, uns)
    assert list(scores["clip_id"]) == ["a"]
    assert scores["bullshit_score"].iloc[0] == pytest.approx(0.4)
