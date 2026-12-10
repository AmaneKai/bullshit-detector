# 0003: Remove unused table contracts

Status: accepted

## Context

The original plan had Team V write per-window features, per-clip features and rater scores.
The `uc_voice` package wrote the first two. Raters were never recruited.
Team V's notebook replaced `uc_voice`. The notebook writes only the `confidence` table.

## Decision

The team removes the `windows`, `clip_features` and `ratings` contracts from `uc_core.tables`.
The team also removes the helpers that only these tables or `uc_voice` used.

## Consequences

1. `uc_core.tables` defines eight tables: `clips`, `words`, `claims`, `claim_nli`, `claim_human`, `unsupported`, `confidence` and `scores`.
2. A future rater study must add the `ratings` contract again, with a new decision file.
3. No results change. No step of the study read these tables.
