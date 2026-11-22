# Contributing

Two teams share this repository. Team V owns `uc_voice`. Team L owns `uc_language`.
Both teams review `uc_core` and `uc_study`.

## Style rules for every file in `docs/`

1. Use the active voice. Name who does each action.
2. Keep every sentence to 20 words or fewer.
3. Put one idea in each sentence and one topic in each paragraph.
4. Use the same word for the same thing. Use the vocabulary in `docs/README.md`.
5. Do not use idioms or slang. Define each technical term at first use.
6. Give the answer first. Give the explanation after it.
7. Write procedures as numbered steps. Start each step with a verb.
8. Put warnings before the step they apply to.
9. Cite sources in author-year form, for example (Miranda et al., 2025). Keep entries in `docs/references.bib`.
10. State limitations. Write "evidence", not "proof".
11. Do not add filler, praise or a closing summary.

## Setup

1. Install uv.
2. Install ffmpeg. On macOS, run `brew install ffmpeg`. The `session` and `transcribe` commands use it to decode audio.
3. Run `uv sync --all-packages`.
4. Run `uv run pytest` and `uv run ruff check`.
5. Run `uv run uc-core paths` to see where data and models go.

Models download on first use. Allow time and disk space for the first run of each command.

| Model | Used by | Size |
|---|---|---|
| Whisper `base.en` | `uc-language session`, `uc-language transcribe` | about 140 MB |
| Wav2Vec2 emotion model | `uc-voice analyze` | about 630 MB |
| DeBERTa NLI model | `uc-language nli` | about 1.7 GB (estimate) |

## Run the pipeline

Run the steps in this order. Each step reads the files of the step before it.

Warning: keep recordings, transcripts and clips out of git. Git already ignores `data/`.

1. Copy the Zoom recording of each session to your computer. Keep it outside the repository.
2. Run `uv run uc-language session --audio <file> --session-id S01`. Use S02, S03 and so on for the other sessions.
3. Open `data/interim/sessions/S01.txt`. Each line shows the start and end time of one sentence.
4. Find where each participant answer starts and ends. Leave out the facilitator speech, the reading time and the Likert answers.
5. Write `data/interim/segments.csv` with the columns `session_id`, `participant_id`, `round`, `program_id`, `start_s` and `end_s`.
6. Run `uv run uc-language cut`. It writes one wav file per clip to `data/raw/` and the clips table to `data/interim/clips.csv`.
7. Listen to the start and the end of each clip. If a cut clips a word, fix `segments.csv` and run step 6 again.
8. Run `uv run uc-language transcribe --clips data/interim/clips.csv --out data/interim`. It writes `words.csv` and `claims.csv`.
9. Run `uv run uc-voice analyze`. It writes `windows.csv` and `clip_features_raw.csv`.
10. Write one answer key per program in `data/keys/<program_id>.yaml`. Copy the starting files from `code-snippets/`. The key format is in `docs/design/pipeline.md`.
11. Tag the claims by following `docs/design/annotation-guide.md`. The commands that export the claim sheet and load the tags are not built yet.
12. Change the input paths in `configs/nli-threshold-sweep.yaml` to end in `.csv`, because the commands write CSV files.
13. Run `uv run uc-study run configs/nli-threshold-sweep.yaml`.

A round is the order of an answer within a session (see `docs/decisions/0002-round-meaning.md`).
A participant ID looks like `P03`. Never use a name.

## Fix common problems

| Message or symptom | Cause | Fix |
|---|---|---|
| `ffmpeg is not installed` | The computer lacks ffmpeg. | Install ffmpeg (Setup, step 2). |
| `segments overlap` | Two segments of one session share time. | Fix the times in `segments.csv`. |
| `lies outside the session` | A segment ends after the session ends. | Check the end time against the transcript. |
| `uc-voice analyze` runs slowly | The emotion model runs on the CPU. | Run `uv run python -c "import torch; print(torch.cuda.is_available())"`. If it prints `False`, the computer has no usable GPU. |
| `uc-voice analyze` fails on the GPU | The GPU backend rejects an operation. | Set `UC_DEVICE=cpu` and run the command again. |

On Windows, the default `torch` install does not use an NVIDIA GPU. Install the CUDA build of `torch` to use it.

## Workflow

Warning: never commit data, models or secrets.

1. Create a branch named `v/<topic>`, `l/<topic>`, or `shared/<topic>`.
2. Make one change with one purpose.
3. Run `uv run pytest` and `uv run ruff check`. Both must pass before review.
4. Open a pull request.

## Review rules

1. A team merges its own package without review from the other team.
2. A change to `uc_core` or `uc_study` needs one reviewer from each team.
3. A change to a table contract needs a decision file in `docs/decisions/`.
4. Each team keeps its own `tests/` and runs them before it opens a pull request.

## Commit format

Write `type: short message`. The types are `feat`, `fix`, `docs`, `test`, `chore` and `exp`.

## Code rules

1. Packages import only `uc_core`. They never import each other.
2. Write type hints everywhere.
3. Mark tests that load models with `@pytest.mark.slow`. Run them with `uv run pytest -m slow`.
4. Review the `.py` file of a notebook, not the `.ipynb` file. Pair notebooks with `jupytext`.
5. Write code that explains itself. Choose names that state the job. Write no comments and no docstrings.
6. Nest control flow at most 3 levels deep. Extract a function when a block grows deeper.
7. Write each rule once (DRY). Put shared constants in `uc_core` or in the package `config.py`.
8. Record the reason for a rule in `docs/`, not in the code. `tests/test_style.py` checks rules 5 and 6.

## Data rules

1. Keep `data/` and `models/` out of git.
2. Use participant IDs. Never use names in file names.
3. Keep the ID-to-name key outside the repository.

## How to add an experiment

1. Write a config in `configs/`, for example `configs/nli-threshold-sweep.yaml`.
2. Run `uv run uc-study run configs/nli-threshold-sweep.yaml`.
3. Check that the runner wrote `experiments/<date>-<name>/`.
4. Commit the config and `metrics.json`. Git ignores large outputs.
5. Compare runs with `uv run uc-study report experiments/`.
6. Write the findings in `docs/design/evaluation-plan.md`, not in the notebook.

Never edit a finished run folder. Change the config to change the experiment.
