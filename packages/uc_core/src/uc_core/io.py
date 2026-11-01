"""Read and write typed tables as Parquet or CSV. The file suffix selects the format."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

from uc_core.schemas import TABLES


def validate_table(df: pd.DataFrame, table: str) -> pd.DataFrame:
    """Check every row against the schema of `table`. Raise `ValueError` on the first bad row."""
    model = TABLES[table]
    missing = [
        name
        for name, field in model.model_fields.items()
        if field.is_required() and name not in df.columns
    ]
    if missing:
        raise ValueError(f"table '{table}' lacks columns: {missing}")
    for idx, record in enumerate(df.to_dict(orient="records")):
        try:
            model.model_validate(record)
        except ValueError as err:
            raise ValueError(f"table '{table}', row {idx}: {err}") from err
    return df


def write_table(df: pd.DataFrame, path: Path | str, table: str | None = None) -> Path:
    """Write `df` to `path`. Validate first when `table` is given."""
    path = Path(path)
    if table is not None:
        validate_table(df, table)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.suffix == ".parquet":
        df.to_parquet(path, index=False)
    elif path.suffix == ".csv":
        df.to_csv(path, index=False)
    else:
        raise ValueError(f"unsupported table format: {path.suffix}")
    return path


def read_table(path: Path | str, table: str | None = None) -> pd.DataFrame:
    """Read a table from `path`. Validate after reading when `table` is given."""
    path = Path(path)
    if path.suffix == ".parquet":
        df = pd.read_parquet(path)
    elif path.suffix == ".csv":
        df = pd.read_csv(path)
    else:
        raise ValueError(f"unsupported table format: {path.suffix}")
    if table is not None:
        validate_table(df, table)
    return df
