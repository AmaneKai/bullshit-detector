from __future__ import annotations

from collections import Counter
from collections.abc import Mapping, Sequence
from pathlib import Path

import pandas as pd
from uc_core.metrics import accuracy, cohen_kappa, f1_per_class
from uc_core.schemas import CLAIM_LABELS, SUPPORTED

from uc_language.nli import PairScore, decide


def export_sample(claims: pd.DataFrame, n: int, seed: int, path: Path) -> pd.DataFrame:
    sample = claims.sample(n=min(n, len(claims)), random_state=seed).sort_values("claim_id")
    sheet = sample[["claim_id", "clip_id", "text"]].assign(label="")
    path.parent.mkdir(parents=True, exist_ok=True)
    sheet.to_csv(path, index=False)
    return sheet


def consensus(human: pd.DataFrame) -> tuple[pd.DataFrame, list[str]]:
    labels, pending = {}, []
    for claim_id, group in human.groupby("claim_id"):
        ranked = Counter(group["label"]).most_common()
        if len(group) < 2 or (len(ranked) > 1 and ranked[0][1] == ranked[1][1]):
            pending.append(str(claim_id))
        else:
            labels[str(claim_id)] = ranked[0][0]
    table = pd.DataFrame({"claim_id": list(labels), "label": list(labels.values())})
    return table, sorted(pending)


def share_or_nan(flags: Sequence[bool]) -> float:
    return sum(flags) / len(flags) if flags else float("nan")


def compare_to_human(nli: pd.DataFrame, human: pd.DataFrame) -> dict[str, float]:
    both = nli[["claim_id", "label"]].merge(
        human[["claim_id", "label"]], on="claim_id", suffixes=("_nli", "_human")
    )
    if both.empty:
        raise ValueError("no claim has both an NLI label and a human label")
    predicted, truth = both["label_nli"].tolist(), both["label_human"].tolist()
    nli_supported = [label == SUPPORTED for label in predicted]
    human_supported = [label == SUPPORTED for label in truth]
    nli_where_human_supported = [
        n for n, h in zip(nli_supported, human_supported, strict=True) if h
    ]
    nli_where_human_not = [n for n, h in zip(nli_supported, human_supported, strict=True) if not h]
    return {
        "n_claims": float(len(both)),
        "accuracy": accuracy(truth, predicted),
        "kappa": cohen_kappa(truth, predicted),
        **{f"f1_{k}": v for k, v in f1_per_class(truth, predicted, CLAIM_LABELS).items()},
        "binary_accuracy": accuracy(human_supported, nli_supported),
        "binary_kappa": cohen_kappa(human_supported, nli_supported),
        "false_unsupported_rate": 1 - share_or_nan(nli_where_human_supported),
        "false_supported_rate": share_or_nan(nli_where_human_not),
    }


def sweep_thresholds(
    scores: Mapping[str, Sequence[PairScore]],
    human: pd.DataFrame,
    thresholds: Sequence[float],
    contradiction_threshold: float = 0.5,
) -> tuple[pd.DataFrame, dict[float, pd.DataFrame]]:
    tables: dict[float, pd.DataFrame] = {}
    rows = []
    for threshold in thresholds:
        decided = [
            decide(claim_id, claim_scores, threshold, contradiction_threshold).model_dump()
            for claim_id, claim_scores in scores.items()
        ]
        tables[threshold] = pd.DataFrame(decided)
        rows.append(
            {"entailment_threshold": threshold, **compare_to_human(tables[threshold], human)}
        )
    return pd.DataFrame(rows), tables
