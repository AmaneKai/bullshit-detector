<div align="center">
  <h1>Bullshit Detector</h1>
  <p><b>Detecting Unsupported Confidence in Spoken Code Presentations:<br/>A Late-Fusion Voice and Language Approach</b></p>
  <p>EMPATHY term project, Group 1, De La Salle University.</p>

  [![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
  [![uv](https://img.shields.io/badge/uv-workspace-DE5FE9?style=flat-square&logo=uv&logoColor=white)](https://docs.astral.sh/uv/)
  [![PyTorch](https://img.shields.io/badge/PyTorch-2.x-EE4C2C?style=flat-square&logo=pytorch&logoColor=white)](https://pytorch.org/)
  [![Hugging Face](https://img.shields.io/badge/Hugging%20Face-Transformers-FFD21E?style=flat-square&logo=huggingface&logoColor=black)](https://huggingface.co/)
  [![scikit-learn](https://img.shields.io/badge/scikit--learn-1.x-F7931E?style=flat-square&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
  [![Typst](https://img.shields.io/badge/Paper-Typst-239DAD?style=flat-square&logo=typst&logoColor=white)](https://typst.app/)
</div>

<p align="center">
  <img src="docs/figures/method-pipeline.png" alt="Pipeline: voice branch gives Confidence, language branch gives Unsupported Level, late fusion multiplies them" width="800"/>
</p>

---

## Table of Contents

1. [Overview](#overview)
2. [Research Questions](#research-questions)
3. [Main Results](#main-results)
4. [Worked Example](#worked-example)
5. [Technology Stack](#technology-stack)
6. [Reused Models and Tools](#reused-models-and-tools)
7. [Local Setup](#local-setup)
   - [Prerequisites](#prerequisites)
   - [Installation](#installation)
   - [Running the Pipeline](#running-the-pipeline)
8. [Expected Outputs](#expected-outputs)
9. [Study Materials and Dataset](#study-materials-and-dataset)
10. [Annotation Procedure](#annotation-procedure)
11. [Presentation and Guides](#presentation-and-guides)
12. [Project Structure](#project-structure)
13. [Access and Privacy](#access-and-privacy)
14. [Known Limitations](#known-limitations)
15. [Development Guidelines](#development-guidelines)
16. [Team](#team)

---

## Overview

Students sometimes explain code with more confidence than their understanding supports. We call this **unsupported confidence**, a form of bullshit (Frankfurt, 2005).

A participant explains a C program aloud. Two branches score each answer (clip), and late fusion multiplies the two scores.

| Score | Range | Branch | How |
|---|---|---|---|
| **Confidence C** | 0–1 | Voice | Acoustic features and Wav2Vec2 emotion features, then a ridge regression |
| **Unsupported Level U** | 0–1 | Language | Whisper transcript, then claims, then an NLI check of each claim against a hand-written answer key |
| **Bullshit Score B** | 0–1 | Fusion | B = C × U |

B is evidence of a possible bluff. It is not proof of intent.

**Study.** Five participants explained an easy and a hard C program over Zoom. This gave 12 answers and 247 claims. Two annotators tagged every claim, and a third settled disagreements.

The full paper is [`paper/main.pdf`](paper/main.pdf).

---

## Research Questions

| | Question | Hypothesis |
|---|---|---|
| **RQ1** | Does a pretrained NLI model agree with human annotators on claim labels better than a TF-IDF baseline? | NLI beats TF-IDF |
| **RQ2** | Can a voice-only model, trained on other participants, tell a participant's easy answer from their hard one? | More and longer pauses on hard code |
| **RQ3** | Is B higher on the hard program than on the easy one? | Higher U on hard code |

---

## Main Results

| | Result |
|---|---|
| Annotator agreement (A1 vs. A2) | κ 0.31 (binary 0.33) |
| **RQ1:** NLI vs. human labels | κ 0.21, below TF-IDF 0.29. Binary κ 0.38, above TF-IDF 0.30 |
| **RQ1, post hoc:** random forest on NLI and TF-IDF features | Binary κ 0.59 on held-out participants (10 seeds, 0.57–0.62) |
| **RQ2:** voice model | Easy above hard for 4 of 5 participants. Segment AUC 0.64 |
| **RQ3:** Bullshit Score | Higher on hard for 3 of 5 (mean .15 → .22). 4 of 5 with human U |

[`analysis/results.ipynb`](analysis/results.ipynb) shows every number, table and figure, with its outputs saved.

### RQ1: claim labels

| People vs. NLI labels | Checker agreement with the human labels |
|---|---|
| <img src="docs/figures/nlp-labels-people-vs-nli.png" width="400"/> | <img src="docs/figures/nlp-4-checker-comparison.png" width="400"/> |
| NLI called 64 claims contradicted. People called 13. | The random forest agreed best with the human labels. |

| Threshold sweep | Unsupported Level per clip |
|---|---|
| <img src="docs/figures/nlp-3-threshold-sweep.png" width="400"/> | <img src="docs/figures/nlp-5-u-per-clip.png" width="400"/> |
| τ = 0.1 gave the best κ. | Forest U follows human U (r = 0.91). Bare NLI does not (r = 0.57). |

### RQ3: fusion

| Fusion map | Easy vs. hard, each score alone and fused |
|---|---|
| <img src="docs/figures/fusion-1-map.png" width="400"/> | <img src="docs/figures/fusion-4-ablation.png" width="400"/> |
| Each clip placed by C and U. Top right is the bluff corner. | U alone separates easy from hard best (AUC .72). C points the other way (.20). |

---

## Worked Example

This example follows one claim to its label, then one clip to its Bullshit Score.

### 1. One claim → one label

The claim below is **made up**, because real claims are participant data. We ran it through the real NLI model.

| Step | Value |
|---|---|
| Program | `p1-highest-score` ([code](data/code/p1-highest-score.c), [key](data/keys/p1-highest-score.yaml)) |
| Claim (made up) | "The loop starts at index 1 because the first score is already the highest." |
| Best key fact | "The loop starts at index 1, because index 0 is already the highest so far." |
| NLI entailment, best premise | **0.999** |
| NLI contradiction against "does not" lines | 0.001 |
| Rule | Entailment ≥ τ = 0.1, and no "does not" line contradicted |
| Label | **Supported** |

The NLI model compares the claim with each key fact, with all facts joined, and with each "does not" line. It never sees the code.

### 2. One clip → U, C and B

This is a real clip from the study: P03's hard answer (`P03_r3`, program `p4-hello-world`).

| Step | Value |
|---|---|
| Claims in the clip | 31 |
| Unsupported Level U (forest) | share of claims labeled not supported = **.68** (human labels: .58) |
| Confidence C (voice model) | **.47** (P03's easy clip: .36) |
| Bullshit Score B | C × U = .47 × .68 = **.32** |

This clip shows the pattern the system looks for: confident speech with mostly unsupported claims. Seven of its unsupported claims were true but missing from the answer key, so part of this U comes from the key, not from P03.

---

## Technology Stack

### Language branch and analysis

| Technology | Purpose |
|---|---|
| Python 3.12 | Language |
| uv | Workspace, dependencies and lock file (`uv.lock`) |
| faster-whisper | Transcription with word timings |
| Hugging Face transformers, PyTorch | NLI model |
| sentence-transformers | Text similarity |
| scikit-learn | TF-IDF baseline, random forest, metrics |
| pandas, numpy, pydantic | Tables and table checks |
| typer | Command line `uc-language` |
| ffmpeg | Audio decoding and cutting |

### Voice branch

| Technology | Purpose |
|---|---|
| praat-parselmouth | Pitch, intensity, pauses, voiced speech |
| Hugging Face transformers, PyTorch | Wav2Vec2 emotion features |
| scikit-learn | Ridge regression for Confidence |
| JupyterLab, matplotlib | Notebook and figures |

### Quality and writing

| Technology | Purpose |
|---|---|
| pytest | Unit tests |
| ruff | Linting and formatting |
| Typst (charged-ieee template) | Paper |

---

## Reused Models and Tools

We did not train or fine-tune these models. They download on first use.

| Model | Use | Source |
|---|---|---|
| Whisper `base.en` | Transcription | OpenAI, via faster-whisper |
| `MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli` | NLI, zero-shot | Hugging Face |
| `audeering/wav2vec2-large-robust-12-ft-emotion-msp-dim` | Arousal, dominance and valence | Hugging Face |

**What the team made:**
- the C programs, the answer keys, the session slides and the facilitator script (see [Study Materials and Dataset](#study-materials-and-dataset));
- the study protocol and the annotation guide;
- the pipeline and the claim splitter;
- the voice feature set and the ridge model;
- the random forest, the fusion and all analyses.

We collected and annotated the data ourselves. We used no third-party dataset.

---

## Local Setup

### Prerequisites

| Requirement | Version | Download |
|---|---|---|
| Python | 3.12 | Installed by uv |
| uv | Recent | https://docs.astral.sh/uv/ |
| ffmpeg | Any recent | macOS: `brew install ffmpeg` |
| Git | Any recent | https://git-scm.com/ |
| Disk space | About 3 GB | For the models on the first run |

### Installation

**1. Clone the repository:**

```bash
git clone https://github.com/AmaneKai/bullshit-detector.git
cd bullshit-detector
```

**2. Install all packages:**

```bash
uv sync --all-packages
```

**3. Run the tests.** They need no data and no models.

```bash
uv run pytest
uv run ruff check
```

**4. Open the results notebook:**

```bash
uv run jupyter lab analysis/results.ipynb
```

### Running the Pipeline

The pipeline needs the private recordings (see [Access and Privacy](#access-and-privacy)). [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md) gives every step in detail.

```bash
uv run uc-language --help                  # list the commands
uv run uc-language session --audio <file> --session-id S01
uv run uc-language cut                     # one WAV per clip
uv run uc-language transcribe --clips data/interim/clips.csv --out data/interim
uv run uc-language tag-sheets              # annotation sheets
uv run uc-language collect-tags            # human labels and agreement
uv run uc-language nli                     # NLI labels, threshold sweep, TF-IDF baseline
uv run python analysis/forest.py           # random forest (post hoc)
uv run python analysis/fuse.py             # B per clip and the ablation
```

Run [`voice/participant_comparison.ipynb`](voice/participant_comparison.ipynb) for Confidence before `fuse.py`.

---

## Expected Outputs

| Step | Output |
|---|---|
| `uc-language cut` | One WAV per clip and the clips table |
| `uc-language transcribe` | Word timings and the claims table |
| `uc-language nli` | Label and entail, neutral and contradict probabilities per claim, U per clip, the threshold sweep and the TF-IDF baseline ([`experiments/2026-12-10-nli-sweep/`](experiments/2026-12-10-nli-sweep/)) |
| `analysis/forest.py` | Forest metrics per seed, robustness checks and forest U per clip ([`experiments/2026-12-10-learned-combination/`](experiments/2026-12-10-learned-combination/)) |
| Voice notebook | Confidence per clip, figures and an HTML report |
| `analysis/fuse.py` | C, U and B per clip, and the ablation ([`experiments/2026-12-10-fusion/`](experiments/2026-12-10-fusion/)) |

---

## Study Materials and Dataset

### Materials shown to participants

| File | Content |
|---|---|
| [`data-collection/EMPATHY-DATACOLLECTION-PPT.pdf`](data-collection/EMPATHY-DATACOLLECTION-PPT.pdf) | Session slides: rounds, timing and rules |
| [`data-collection/data_collection_facilitator_script.md`](data-collection/data_collection_facilitator_script.md) | Facilitator script: what to say and do in each phase, the 4 Likert questions and troubleshooting |
| [`data-collection/code-snippets/`](data-collection/code-snippets/) | The 4 programs as shown (problem statement and C code) |
| [`data/code/`](data/code/) | The same 4 programs as C source |
| [`data/keys/`](data/keys/) | One answer key per program: the facts the code does, and what it does not do |

### Programs

| Program | Difficulty | Use |
|---|---|---|
| `p1-highest-score` | Easy | Main |
| `p6-two-paths` | Hard | Main |
| `p3-reverse-array` | Easy | Backup |
| `p4-hello-world` | Hard | Backup, given when a participant handled the main hard program well |

### Session

1. The facilitator shows the session slides and the rules.
2. Each round, the participant gets one program and up to 4 minutes to read it.
3. The participant explains the code aloud, line by line, in English. They may not say "I don't know".
4. After each round, the participant answers 4 questions on a 1–5 scale: confidence in the explanation, understanding of the problem, difficulty of the problem, difficulty of the code.

### Dataset

| | Count |
|---|---|
| Participants | 5 (`P01`–`P05`) |
| Sessions | 5, over Zoom, recorded |
| Clips (answers) | 12 |
| Claims | 247 |
| Annotators | 3 (two tag each claim, a third settles ties) |

| Clip | Program | Claims |
|---|---|---|
| P01_r1 | p1-highest-score | 9 |
| P01_r2 | p6-two-paths | 9 |
| P02_r1 | p6-two-paths | 37 |
| P02_r2 | p4-hello-world | 43 |
| P02_r3 | p1-highest-score | 41 |
| P03_r1 | p6-two-paths | 6 |
| P03_r2 | p1-highest-score | 9 |
| P03_r3 | p4-hello-world | 31 |
| P04_r1 | p1-highest-score | 18 |
| P04_r2 | p6-two-paths | 12 |
| P05_r1 | p1-highest-score | 11 |
| P05_r2 | p6-two-paths | 21 |

A clip ID is `<participant>_r<round>`. The round is the order of the answer in the session. A claim ID adds `-c<number>`, for example `P01_r1-c01`.

The fusion uses one easy and one hard clip per participant, 10 clips in total. [`data/README.md`](data/README.md) gives the layout of the private data folder.

---

## Annotation Procedure

[`docs/design/annotation-guide.md`](docs/design/annotation-guide.md) defines the labels. [`data/labels/tagging/HOW-TO-TAG.md`](data/labels/tagging/HOW-TO-TAG.md) is the sheet the annotators followed, and [`keys.md`](data/labels/tagging/keys.md) is the answer-key page they tagged against.

| Label | Meaning |
|---|---|
| **Supported** | The answer key backs the claim |
| **Unsupported** | The key neither backs nor contradicts it |
| **Contradicted** | The key says the opposite |

1. Two annotators tag each claim on their own.
2. A third annotator settles disagreements.
3. The settled labels are the ground truth for RQ1.

### Agreement

| | Claims | Raw agreement | κ (3 labels) | κ (supported or not) |
|---|---|---|---|---|
| A1 vs. A2 | 247 | 61% | 0.31 | 0.33 |

A1 and A2 disagreed on 96 claims. A3 tagged only those 96. A3 sided with A1 on 74% of them and with A2 on 21%.

<p align="center"><img src="docs/figures/nlp-1-annotator-agreement.png" width="500"/></p>

---

## Presentation and Guides

| File | Content |
|---|---|
| [`presentation/EMPATHY-FINAL-PRESENTATION.pdf`](presentation/EMPATHY-FINAL-PRESENTATION.pdf) | Final presentation slides (18 slides) |
| [`presentation/guides/nlp-team-guide.pdf`](presentation/guides/nlp-team-guide.pdf) | Explainer for the language branch: NLI, the random forest and the results |
| [`presentation/guides/fusion-team-guide.pdf`](presentation/guides/fusion-team-guide.pdf) | Explainer for late fusion: the formula, the fusion map and the ablation |

---

## Project Structure

```
.
├── analysis                        # Post hoc analysis
│   ├── forest.py                   # Random forest on NLI and TF-IDF features
│   ├── fuse.py                     # Late fusion (B = C × U) and the ablation
│   ├── voice_check.py              # Nested voice models
│   ├── study.py                    # Helpers for the notebook
│   └── results.ipynb               # Every result, outputs saved
├── configs                         # Parameters of the NLI sweep
├── core                            # Package uc_core
│   ├── src/uc_core                 # Table formats, paths, metrics, fusion formula
│   └── tests
├── language                        # Package uc_language (language branch)
│   ├── src/uc_language             # Cut, transcribe, claims, NLI, annotation, CLI
│   ├── tests                       # Unit tests with made-up fixtures
│   └── clipped                     # Clips (ignored by git)
├── voice                           # Voice branch
│   ├── participant_comparison.ipynb  # Features, comparison, Confidence model
│   └── clipped                     # Clips (ignored by git)
├── experiments                     # One folder per run: results as CSV
├── docs
│   ├── figures                     # Result figures used in this README
│   ├── design                      # Pipeline, protocol, annotation guide, evaluation plan, limitations
│   ├── decisions                   # One file per design decision
│   └── CONTRIBUTING.md             # Full pipeline steps
├── data                            # Private data (ignored by git), except:
│   ├── code                        # The 4 C programs
│   ├── keys                        # One answer key per program
│   └── labels/tagging              # Annotator instructions and key page
├── data-collection                 # Study materials shown to participants
│   ├── EMPATHY-DATACOLLECTION-PPT.pdf  # Session slides: rounds, rules, timing
│   ├── data_collection_facilitator_script.md  # What the facilitator says and does
│   └── code-snippets               # The C programs as shown (main and backup)
├── paper                           # Paper source (Typst) and main.pdf
├── presentation                    # Final slides and the team explainers
├── tests                           # Workspace tests
├── CITATION.cff                    # How to cite this repository
├── pyproject.toml                  # Workspace settings
└── uv.lock                         # Locked dependency versions
```

---

## Access and Privacy

**Not included:**
- recordings and clips;
- transcripts and claim text;
- annotation sheets, human labels and self-ratings.

These are personal data from the participants. Git ignores `data/` (except the programs, answer keys and tagging instructions, which the team wrote), `models/`, `language/clipped/` and `voice/clipped/`.

**Included:** results with participant IDs (`P01`–`P05`) and numbers only. No file uses names. The ID-to-name list stays outside the repository.

**Consent.** Participants joined through a sign-up form with a data privacy notice and confirmed consent to recording at the start of each session. Recordings stay in a restricted team folder.

**Rerunning.** Because the data is private, `analysis/results.ipynb` cannot be rerun from this repository. Its saved outputs show every result. The voice notebook also keeps its outputs, so its tables and figures can be read without rerunning it.

The repository holds no API keys, passwords or tokens.

---

## Known Limitations

[`docs/design/limitations.md`](docs/design/limitations.md) and the paper give the full list.

- **Five participants.** The results show a direction, not statistical significance.
- **Answer keys were incomplete.** Some true claims were marked unsupported because the key left out the fact.
- **The random forest is post hoc.** We built it after seeing the NLI results. It needs testing on new participants.
- **The voice model is weak.** Its clip error (.46) is only slightly below a constant baseline (.50).
- **The voice label is a proxy.** The model learns easy vs. hard, not rated confidence.
- **The task is a lab bluff.** Participants could not say "I don't know", so a real bluff may differ.
- **The two teams cut their own clips,** so the voice and language clips of one answer can differ slightly.

---

## Development Guidelines

- Run `uv run pytest` and `uv run ruff check` before each commit.
- Commit messages follow [Conventional Commits](https://www.conventionalcommits.org/en/v1.0.0/), for example `feat:`, `fix:`, `docs:` and `refactor:`.
- Never commit audio, transcripts or participant names.
- [`docs/CONTRIBUTING.md`](docs/CONTRIBUTING.md) gives the writing rules and the full setup.

---

## Team

**EMPATHY Group 1**
De La Salle University

| Name | Team | Owns |
|---|---|---|
| Agraviador, Nash Radley | Voice (audio) | `voice/`: voice features and the Confidence model |
| Tiu, Avram Nathaniel | Voice (audio) | `voice/`: voice features and the Confidence model |
| Calupig, Evan Riley | Language (NLP) | `language/`: transcription, claims, NLI and annotation |
| Ranara, Ramil Carlos | Language (NLP) | `language/`: transcription, claims, NLI and annotation |
| Tacubao, Jan Aviel | Language (NLP) | `language/`: transcription, claims, NLI and annotation |

All five members ran the data collection sessions and wrote the paper. Both teams share `core/`, the fusion and the analysis.

### Citation

GitHub shows **"Cite this repository"** in the sidebar, built from [`CITATION.cff`](CITATION.cff). In APA:

> Agraviador, N. R., Tiu, A. N., Ranara, R. C., Calupig, E. R., & Tacubao, J. A. (2026). *Detecting unsupported confidence in spoken code presentations: A late-fusion voice and language approach* (Version 0.1.0) [Computer software]. https://github.com/AmaneKai/bullshit-detector
