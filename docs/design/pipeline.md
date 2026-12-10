# Pipeline

The pipeline has two branches and one fusion stage. Each stage reads tables and writes tables.
The column `clip_id` joins the tables.

## Diagram

```mermaid
flowchart LR
    A[clips] --> V1[uc_voice: acoustic, emotion]
    V1 --> V2[windows]
    V2 --> V3[per-participant normalization, clip summary]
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
    C --> S[uc_core: fusion]
    L4 --> S
    S --> O[scores]
```

## Stages

1. `uc_voice` loads audio, resamples it to 16 kHz mono and cuts 1-second windows.
2. `uc_voice` extracts acoustic and emotion features and normalizes them per participant.
3. `uc_voice` reduces windows to one vector per clip and fits ridge regression to rater scores.
4. `uc_language` transcribes audio, splits transcripts into claims and compares claims with the answer key.
5. `uc_language` computes the Unsupported Level per clip.
6. `uc_core.scoring` joins both outputs and computes the Bullshit Score.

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
| `scores` | `uc_core` | `clip_id`, `confidence`, `unsupported_level`, `bullshit_score` |

`uc_core.tables` defines each table. A change to a contract needs a decision file in `docs/decisions/`.

## Running one stage

Each stage runs alone from the command line. A researcher can replace or skip any stage.
Packages never import each other. Each stage reads and writes files.

## Preparing session recordings

Team L turns each Zoom recording into clips. Team V reads the clips.

1. Run `uv run uc-language session --audio <file> --session-id S01`. The command writes a 16 kHz mono wav and a timestamped transcript to `data/interim/sessions/`.
2. Read the transcript. Find where each participant answer starts and ends.
3. Write `data/interim/segments.csv` with the columns `session_id`, `participant_id`, `round`, `program_id`, `start_s`, `end_s`.
4. Run `uv run uc-language cut`. The command writes one clip per participant and round, and the `clips` table.

Use these values in the `program_id` column:

| program_id | Program | Role |
|---|---|---|
| `p1-highest-score` | Highest Score | Easy |
| `p6-two-paths` | Two Paths | Hard |
| `p3-reverse-array` | Reverse Array | Easy backup |
| `p4-hello-world` | Hello World | Hard backup |

Example `segments.csv`. Times are in seconds from the start of the session. The second round has two segments because the participant paused:

```csv
session_id,participant_id,round,program_id,start_s,end_s
S05,P05,1,p1-highest-score,789.6,899.4
S05,P05,2,p6-two-paths,1311.2,1492.0
S05,P05,2,p6-two-paths,1512.5,1607.5
```

Keep out the facilitator speech, the reading time and the Likert answers.
Segments of the same round join into one clip. Segments must not overlap.
The `cut` command rejects a segment that lies outside the session.

## Language branch rules

### Answer key

One YAML file per program: `data/keys/<program_id>.yaml`. The file name equals `program_id`.

```yaml
program_id: prog-max
facts:
  - It goes through the list once.
  - It returns the biggest number.
not_in_code:
  - It does not use a hash map.
```

`facts` must hold at least one non-blank line. `not_in_code` is optional.

### Claims

1. A word that ends in `.`, `!` or `?` closes a sentence.
2. The splitter removes fillers (um, uh, hmm, er) from each sentence.
3. A sentence is a claim when it has at least 4 words and is not a question. A sentence that ends in `?` is a question only when it starts with a question word such as "what", "is" or "does". Whisper puts `?` on hesitant statements, and those stay claims.
4. A sentence is not a claim when it only admits ignorance ("I do not know"), only fills time ("okay so"), or starts with "let me think".
5. A claim keeps the start and end time of its words.

This is a first rule-based version. The annotators and experiment E1 check it.

### Claim label

NLI scores each claim against each key fact. It also scores the claim against all facts joined into one premise.
The joined premise lets a compound claim match two facts at once.
NLI also scores the claim against each `not_in_code` fact. The label comes from three thresholds.

1. `contradicted`: some `not_in_code` fact has `p_contra` at or above the `not_in_code` threshold. This rule runs first.
2. `supported`: some fact or the joined premise has `p_entail` at or above the entailment threshold.
3. `contradicted`: no fact supports the claim, and some fact has `p_contra` at or above the contradiction threshold.
4. `unsupported`: every other claim.

The entailment and contradiction thresholds start at 0.5. The `not_in_code` threshold starts at 0.8.
Experiment E1 sets the final values on human-tagged claims.
A `not_in_code` fact never supports a claim. It only vetoes support.
`unsupported` means that the key does not entail the claim. It does not mean that the claim is false.

### Unsupported Level

The Unsupported Level of a clip is the number of claims not labelled `supported`, divided by the number of claims.
A clip with no claims has no Unsupported Level and gets no row.

### Comparison with humans

`uc_language.annotation.compare_to_human` reports accuracy, kappa and F1 per label.
It also reports the same scores for supported against not supported.
`false_unsupported_rate` is the share of human-supported claims that NLI did not support.

### Voice features

`uc_voice.acoustic` uses the audio only. It does not read the transcript.
Run `uv run uc-voice analyze` to extract the features of every clip in `data/interim/clips.csv`.
The command writes two files to `data/interim/`.

| File | Content |
|---|---|
| `windows.csv` | One row per 1-second window: `clip_id`, `window_idx`, `t_start`, arousal, dominance, valence. |
| `clip_features_raw.csv` | One row per clip: acoustic features and the mean and standard deviation of each emotion value. |

`clip_features_raw.csv` is not normalized. Team V's notebook z-scores features within each participant.
A window shorter than 1 second at the end of a clip stays in `windows.csv` when it lasts at least 0.5 seconds.

Acoustic features per clip:

| Feature | Meaning |
|---|---|
| `latency_s` | Time until the first sounding interval starts. |
| `pause_count`, `total_pause_s`, `longest_pause_s` | Silences between sounding intervals. |
| `voiced_fraction` | Share of pitch frames with a detected pitch. |
| `pitch_mean_hz`, `pitch_sd_hz`, `pitch_range_hz` | Pitch level and spread. The range runs from the 5th to the 95th percentile. |
| `pitch_std_semitones` | Pitch spread in semitones. It does not depend on the speaker's voice height. |
| `intensity_mean_db`, `intensity_sd_db` | Loudness level and spread. |
| `mfcc_1` to `mfcc_12` | Mean of each mel-frequency cepstral coefficient. |

Speech rate is not built. It needs the transcript, and the acoustic features use audio only.

The values follow the audio team's notebook, but they come from `librosa` and `numpy` instead of `parselmouth`.
On three clips, the pitch mean, the intensity and the latency match the notebook within a few percent.
The pause counts differ by up to 6 from the notebook counts, and MFCC values differ in scale.
A silence is a stretch more than 25 dB below the loudest point of the clip.
One loud spike can therefore raise the pause counts of a whole clip.

The emotion model runs on the best device found: CUDA, then MPS, then the CPU.
Set `UC_DEVICE=cpu` to force the CPU.
Batches of 8 windows run about 3.7 times faster than one window at a time on an Apple GPU, with the same scores.

## Analyses after the human tags

The team added these analyses after it saw the NLI results. The paper reports them as post hoc.

### Learned combination

`experiments/2026-12-10-learned-combination/learned_combination.py` trains a random forest per held-out participant.
It never loads the NLI model. It reads the cached scores in `data/interim/nli_scores.json`.
Each claim gets seven inputs.

| Input | Meaning |
|---|---|
| `entail_max`, `entail_mean` | Highest and mean entailment over the key facts |
| `contra_max`, `neutral_max` | Highest contradiction and neutral score over the key facts |
| `not_in_code_contra` | Highest contradiction against a "does not" line |
| `tfidf` | Cosine similarity to the closest key fact |
| `words` | Claim length in words |

The script repeats training with 10 seeds and reports the mean kappa.
It also holds out programs instead of participants, and drops claim length, to test robustness.
Seed 0 gives the Unsupported Level per clip that fusion uses.

### Confidence from Team V

Team V cut its own clips of the same answers and ran its notebook on them.
For P02 and P03, the hard backup counts as the hard answer, as decision 0002 allows.
Its features are computed with Praat through Parselmouth, not with `uc-voice analyze`.
The team matched each Team V clip to its place in the session recording to assign the `clip_id`.

### Fusion

`experiments/2026-12-10-fusion/fuse.py` joins Confidence and the Unsupported Level with `uc_core.scoring.compute_scores`.
It writes `scores.csv` with one row per clip.
It also writes `ablation.csv`, which scores audio only, text only and fused against the hard label.
`voice_nested.py` checks other voice models, chosen by nested leave-one-participant-out.
