# Decisions

One short file per decision. Name files `NNNN-topic.md`. Each file has the sections Context, Decision and Consequences.

Decisions:

1. 0001: table format. Open. The study used CSV for every table.
2. 0002: round means the order of an answer. Difficulty comes from `program_id`.
3. 0003: the `windows`, `clip_features` and `ratings` contracts are removed.

Settled without a file: the NLI checkpoint is `DeBERTa-v3-large`. The entailment threshold comes from the sweep.
