import math

import pandas as pd
import pytest
from uc_core.io import read_table, write_table
from uc_core.metrics import f1_per_class, mae, pearson_r, r2, weighted_kappa
from uc_core.schemas import TABLES


def test_all_contract_tables_exist() -> None:
    assert set(TABLES) == {
        "clips", "words", "claims", "claim_nli", "claim_human", "unsupported",
        "windows", "clip_features", "ratings", "confidence", "scores",
    }  # fmt: skip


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
