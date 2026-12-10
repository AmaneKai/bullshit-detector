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

The study has 5 participants. Each participant explains an easy and a hard C program aloud.
The participant may not say "I don't know". `docs/design/study-protocol.md` gives the details.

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
4. Run `uv run uc-language --help` and `uv run uc-voice --help` to see the commands.

Models download on first use. The repository stores no models and no data.

## Repository map

| Path | Content |
|---|---|
| `packages/uc_core` | Shared schemas, paths, table I/O, metrics, fusion |
| `packages/uc_voice` | Voice branch (Team V) |
| `packages/uc_language` | Language branch (Team L) |
| `configs/` | One YAML file per experiment |
| `experiments/` | One folder per run. Git tracks config and metrics only |
| `notebooks/` | `results.ipynb` shows every result. `study.py` holds its helper functions |
| `audiosys/` | Team V notebook and clips. Not in git, because it holds participant audio |
| `data/`, `models/` | Not in git |
| `docs/design/` | Pipeline, protocol, annotation guide, evaluation plan, limitations |
| `docs/decisions/` | One file per decision |

## Status

The language branch runs from session audio to claims and the NLI check. The voice branch extracts features.
Team V has not built the per-participant normalization or the ridge model yet. No study experiment has run.

## How to cite

Cite the repository by name and commit hash. A paper entry will follow after the study.
