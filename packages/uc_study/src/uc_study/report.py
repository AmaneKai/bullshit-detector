"""Build per-participant tables, round 1 against round 2, and figures."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd


def collect_metrics(experiments: Path) -> pd.DataFrame:
    """Return one row per run folder, with the keys of its `metrics.json` as columns."""
    rows = []
    for metrics_file in sorted(experiments.glob("*/metrics.json")):
        rows.append({"run": metrics_file.parent.name, **json.loads(metrics_file.read_text())})
    return pd.DataFrame(rows)
