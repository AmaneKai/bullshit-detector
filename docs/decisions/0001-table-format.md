# 0001: Table format

Status: open

## Context

The tables are written by several packages. `uc_core.io` reads and writes both Parquet and CSV.
Parquet keeps types. CSV is easy to inspect by hand.

## Decision

Pending. The provisional default is Parquet.

## Consequences

The choice sets the file suffix in every config and in `uc_core.paths.table_path`.
