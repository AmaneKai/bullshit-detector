# unsupported-confidence

This repository holds the code, protocol and documents of a small speech study.
The study tests whether a bluff shows in a voice and in the claims of an answer.

## Purpose

Bullshit is unsupported confidence (Frankfurt, 2005). The repository measures both parts separately and then fuses them.

## Research question

Does the product of vocal Confidence and Unsupported Level separate honest explanations from bluffs?

## Design

A participant explains code aloud. The system scores each clip with two numbers.

- **Confidence** (0 to 1): how confident the speaker sounds. The voice branch computes it.
- **Unsupported Level** (0 to 1): the share of claims that the answer key does not support. The language branch computes it.
- **Bullshit Score** = Confidence × Unsupported Level. Late fusion combines the two.

The score is evidence of a possible bluff. It is not proof of intent.

The study has 4 to 5 participants and two rounds each. Researchers record audio only.

1. Round 1: the participant writes a program and explains it.
2. Round 2: the participant explains one shared unfamiliar program. The participant may not say "I don't know".

## Vocabulary

| Term | Meaning |
|---|---|
| participant | A person in the study. IDs: `P01`, `P02`, … |
| round | The order of the answer within a session, starting at `1` (see decision 0002) |
| clip | One recorded answer: one participant, one round |
| claim | One checkable statement from a transcript |
| answer key | Hand-written plain facts about one program |
| rater | A person who scores confidence from audio only |
| annotator | A person who tags claims against an answer key |

## Quick start

1. Install [uv](https://docs.astral.sh/uv/).
2. Run `uv sync --all-packages`.
3. Run `uv run pytest` to run the fast tests.
4. Run `uv run uc-study --help` to see the experiment commands.

Models download on first use. The repository stores no models and no data.

## Repository map

| Path | Content |
|---|---|
| `packages/uc_core` | Shared schemas, paths, table I/O, metrics, run metadata |
| `packages/uc_voice` | Voice branch (Team V) |
| `packages/uc_language` | Language branch (Team L) |
| `packages/uc_study` | Fusion, ablations, reports, experiment runner |
| `configs/` | One YAML file per experiment |
| `experiments/` | One folder per run. Git tracks config and metrics only |
| `notebooks/` | Exploration only |
| `data/`, `models/` | Not in git |
| `docs/design/` | Pipeline, protocol, annotation guide, evaluation plan, limitations |
| `docs/decisions/` | One file per decision |

## Status

The repository is initialized. The modules are stubs with documented jobs. No experiment has run.
The first experiments are E1 to E6 in the backlog of the initialization brief.

## How to cite

Cite the repository by name and commit hash. A paper entry will follow after the study.
