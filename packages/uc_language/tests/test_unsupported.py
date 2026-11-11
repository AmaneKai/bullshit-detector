import pandas as pd
import pytest
from uc_language.unsupported import unsupported_levels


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
