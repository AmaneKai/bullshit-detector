from __future__ import annotations

import pandas as pd
from uc_core.schemas import SUPPORTED


def unsupported_levels(claims: pd.DataFrame, labels: pd.DataFrame) -> pd.DataFrame:
    merged = claims[["claim_id", "clip_id"]].merge(labels[["claim_id", "label"]], on="claim_id")
    if len(merged) != len(claims):
        missing = sorted(set(claims["claim_id"]) - set(merged["claim_id"]))
        raise ValueError(f"claims without a label: {missing}")
    grouped = merged.groupby("clip_id")["label"]
    table = pd.DataFrame(
        {
            "n_claims": grouped.size(),
            "unsupported_level": grouped.apply(lambda s: float((s != SUPPORTED).mean())),
        }
    )
    return table.reset_index()
