import math

import pandas as pd
import pytest
from uc_core.scoring import (
    accuracy,
    cohen_kappa,
    compute_scores,
    f1_per_class,
    mae,
    pearson_r,
    r2,
    safe_auc,
    weighted_kappa,
)
from uc_core.tables import TABLES, read_table, write_table


def test_all_contract_tables_exist() -> None:
    assert set(TABLES) == {
        "clips",
        "words",
        "claims",
        "claim_nli",
        "claim_human",
        "unsupported",
        "windows",
        "clip_features",
        "ratings",
        "confidence",
        "scores",
    }


def test_round_trip_csv_and_parquet(tmp_path) -> None:
    df = pd.DataFrame({"clip_id": ["c1"], "rater_id": ["R1"], "score_1_5": [4]})
    for suffix in (".csv", ".parquet"):
        path = write_table(df, tmp_path / f"ratings{suffix}", table="ratings")
        assert read_table(path, table="ratings").equals(df)


def test_invalid_row_is_rejected(tmp_path) -> None:
    df = pd.DataFrame({"clip_id": ["c1"], "rater_id": ["R1"], "score_1_5": [9]})
    with pytest.raises(ValueError):
        write_table(df, tmp_path / "ratings.csv", table="ratings")


def test_feature_tables_accept_extra_columns(tmp_path) -> None:
    df = pd.DataFrame({"clip_id": ["c1"], "window_idx": [0], "mfcc_1": [0.3]})
    write_table(df, tmp_path / "windows.csv", table="windows")


def test_metrics() -> None:
    assert mae([1, 2], [1, 4]) == 1.0
    assert pearson_r([1, 2, 3], [2, 4, 6]) == pytest.approx(1.0)
    assert math.isnan(pearson_r([1, 1, 1], [1, 2, 3]))
    assert r2([1, 2, 3], [1, 2, 3]) == 1.0
    assert weighted_kappa([1, 2, 3, 4], [1, 2, 3, 4]) == 1.0
    f1 = f1_per_class(["a", "b"], ["a", "a"], ["a", "b"])
    assert f1["b"] == 0.0 and f1["a"] > 0


def test_accuracy_and_nominal_kappa() -> None:
    labels = ["supported", "unsupported", "contradicted", "supported"]
    assert accuracy(labels, labels) == 1.0
    assert cohen_kappa(labels, labels) == 1.0
    assert accuracy(["a", "b"], ["a", "a"]) == 0.5


def test_auc_is_one_for_a_perfect_ranking() -> None:
    assert safe_auc([True, True, False, False], [0.9, 0.8, 0.2, 0.1]) == 1.0


def test_auc_is_nan_when_one_class_is_present() -> None:
    assert math.isnan(safe_auc([True, True], [0.4, 0.6]))


def test_auc_rejects_mismatched_lengths() -> None:
    with pytest.raises(ValueError):
        safe_auc([True, False], [0.5])


def test_bullshit_score_is_product() -> None:
    conf = pd.DataFrame({"clip_id": ["a", "b"], "confidence_pred": [0.8, 0.5]})
    uns = pd.DataFrame({"clip_id": ["a"], "unsupported_level": [0.5]})
    scores = compute_scores(conf, uns)
    assert list(scores["clip_id"]) == ["a"]
    assert scores["bullshit_score"].iloc[0] == pytest.approx(0.4)
