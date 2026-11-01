# Pipeline

The pipeline has two branches and one fusion stage. Each stage reads tables and writes tables.
The column `clip_id` joins the tables.

## Diagram

```mermaid
flowchart LR
    A[clips] --> V1[uc_voice: preprocess, acoustic, emotion]
    V1 --> V2[windows]
    V2 --> V3[speaker_norm, aggregate]
    V3 --> V4[clip_features]
    R[ratings] --> V5[uc_voice: model]
    V4 --> V5
    V5 --> C[confidence]
    A --> L1[uc_language: transcribe]
    L1 --> W[words]
    W --> L2[claims]
    L2 --> L3[claim_nli]
    K[answer keys] --> L3
    L3 --> L4[unsupported]
    C --> S[uc_study: fusion]
    L4 --> S
    S --> O[scores]
```

## Stages

1. `uc_voice` loads audio, resamples it to 16 kHz mono and cuts 1-second windows.
2. `uc_voice` extracts acoustic and emotion features and normalizes them per participant.
3. `uc_voice` reduces windows to one vector per clip and fits ridge regression to rater scores.
4. `uc_language` transcribes audio, splits transcripts into claims and compares claims with the answer key.
5. `uc_language` computes the Unsupported Level per clip.
6. `uc_study` joins both outputs and computes the Bullshit Score.

## Data contracts

Each table has one row per item. Claim labels are `supported`, `unsupported` and `contradicted`.

| Table | Written by | Columns |
|---|---|---|
| `clips` | `uc_core` | `clip_id`, `participant_id`, `round`, `program_id`, `audio_path`, `duration_s` |
| `words` | `uc_language` | `clip_id`, `word`, `start_s`, `end_s` |
| `claims` | `uc_language` | `claim_id`, `clip_id`, `text`, `start_s`, `end_s` |
| `claim_nli` | `uc_language` | `claim_id`, `label`, `p_entail`, `p_neutral`, `p_contra` |
| `claim_human` | `uc_language` | `claim_id`, `annotator_id`, `label` |
| `unsupported` | `uc_language` | `clip_id`, `n_claims`, `unsupported_level` |
| `windows` | `uc_voice` | `clip_id`, `window_idx`, feature columns |
| `clip_features` | `uc_voice` | `clip_id`, feature columns (normalized) |
| `ratings` | `uc_voice` | `clip_id`, `rater_id`, `score_1_5` |
| `confidence` | `uc_voice` | `clip_id`, `fold`, `confidence_pred`, `confidence_label` |
| `scores` | `uc_study` | `clip_id`, `confidence`, `unsupported_level`, `bullshit_score` |

`uc_core.schemas` defines each table. A change to a contract needs a decision file in `docs/decisions/`.

## Running one stage

Each stage runs alone from the command line. A researcher can replace or skip any stage.
Packages never import each other. The runner `uc_study.run` calls stages through their CLI.
