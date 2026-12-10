# Contributing

Two teams share this repository. Team V owns `voice/`. Team L owns `uc_language`.
Both teams review `uc_core`.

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
5. Read `data/README.md` to see where data goes. Models download to `models/`.
6. Run `uv run jupyter lab` and open `analysis/results.ipynb` to see every result.

Models download on first use. Allow time and disk space for the first run of each command.

| Model | Used by | Size |
|---|---|---|
| Whisper `base.en` | `uc-language session`, `uc-language transcribe` | about 140 MB |
| Wav2Vec2 emotion model | `voice/participant_comparison.ipynb` | about 1.2 GB |
| DeBERTa NLI model | `uc-language nli` | about 1.7 GB (estimate) |

## Run the pipeline

Run the steps in this order. Each step reads the files of the step before it.

Warning: keep recordings, transcripts and clips out of git. Git already ignores `data/`.

1. Copy the Zoom recording of each session to your computer. Keep it outside the repository.
2. Run `uv run uc-language session --audio <file> --session-id S01`. Use S02, S03 and so on for the other sessions.
3. Open `data/interim/sessions/S01.txt`. Each line shows the start and end time of one sentence.
4. Find where each participant answer starts and ends. Leave out the facilitator speech, the reading time and the Likert answers.
5. Write `data/interim/segments.csv` with the columns `session_id`, `participant_id`, `round`, `program_id`, `start_s` and `end_s`.
6. Run `uv run uc-language cut`. It writes one wav file per clip to `language/clipped/` and the clips table to `data/interim/clips.csv`.
7. Listen to the start and the end of each clip. If a cut clips a word, fix `segments.csv` and run step 6 again.
8. Run `uv run uc-language transcribe --clips data/interim/clips.csv --out data/interim`. It writes `words.csv` and `claims.csv`.
9. Team V puts its clips in `voice/clipped/` and runs `voice/participant_comparison.ipynb`.
10. Write one answer key per program in `data/keys/<program_id>.yaml`. The key format is in `docs/design/pipeline.md`.
11. Run `uv run uc-language tag-sheets --annotators A1,A2 --code data/code`. It writes one sheet per annotator and `keys.md` to `data/labels/tagging/`.
12. Give each annotator a sheet, `keys.md` and `docs/design/annotation-guide.md`.
13. Run `uv run uc-language collect-tags --first A1 --second A2 --tiebreaker A3`. It reports agreement, writes `data/labels/claim_human.csv` and writes a tie-breaker sheet.
14. After the tie-breaker fills the sheet, run step 13 again.
    When new clips arrive, run steps 11 to 14 again. Step 11 skips claims that already sit in a sheet and writes `tags_<ID>_2.csv`, `_3` and so on.
15. Run `uv run uc-language nli --config configs/nli-threshold-sweep.yaml --out experiments/<date>-nli-threshold-sweep`.
    It writes `sweep.csv` (NLI against the humans), `sweep_without_not_in_code.csv` (the same sweep with the "does not" rule off), `baseline_tfidf.csv` (TF-IDF against the humans) and `unsupported.csv`.
    `unsupported.csv` holds the Unsupported Level per clip at the threshold with the highest kappa.
16. Run `uv run python analysis/forest.py`.
    It trains the post hoc random forest and writes the Unsupported Level per clip to `unsupported_forest.csv`.
17. Save Team V's held-out Confidence as `data/interim/voice/confidence.csv`. Team V runs its notebook on its own clips.
    `data/interim/clips_audioteam.csv` maps each Team V clip to our `clip_id`.
18. Run `uv run python analysis/fuse.py`. It writes `scores.csv` and `ablation.csv`.
19. Open `analysis/results.ipynb` and choose Run All. Every table and figure of the paper appears.

A round is the order of an answer within a session (see `docs/decisions/0002-round-meaning.md`).
A participant ID looks like `P03`. Never use a name.

## Compile the paper

The paper source is in `paper/`. Typst turns it into a PDF.

Warning: edit the paper in one place only, either here or in typst.app. Two copies lose changes.

1. Install Typst. On macOS, run `brew install typst`.
2. From the repository root, run `typst compile paper/main.typ paper/main.pdf`.
3. Open `paper/main.pdf`. Check that it has 6 pages or fewer.
4. While you edit, run `typst watch paper/main.typ paper/main.pdf`. It rebuilds the PDF on every save.

The first compile downloads the `charged-ieee` and `fletcher` packages. It needs an internet connection.
Warnings about missing TeX Gyre fonts are harmless. Typst uses a fallback font.
References live in `paper/refs.bib`. Cite them in the text with `@key`, for example `@cohen1960kappa`.

## Fix common problems

| Message or symptom | Cause | Fix |
|---|---|---|
| `ffmpeg is not installed` | The computer lacks ffmpeg. | Install ffmpeg (Setup, step 2). |
| `segments overlap` | Two segments of one session share time. | Fix the times in `segments.csv`. |
| `lies outside the session` | A segment ends after the session ends. | Check the end time against the transcript. |
| The voice notebook runs slowly | The emotion model runs on the CPU. | Run `uv run python -c "import torch; print(torch.cuda.is_available())"`. If it prints `False`, the computer has no usable GPU. |

On Windows, the default `torch` install does not use an NVIDIA GPU. Install the CUDA build of `torch` to use it.

## Workflow

Warning: never commit data, models or secrets.

1. Create a branch named `v/<topic>`, `l/<topic>`, or `shared/<topic>`.
2. Make one change with one purpose.
3. Run `uv run pytest` and `uv run ruff check`. Both must pass before review.
4. Open a pull request.

## Review rules

1. A team merges changes to its own folder (`language/` or `voice/`) without review from the other team.
2. A change to `core/` needs one reviewer from each team.
3. A change to a table contract needs a decision file in `docs/decisions/`.
4. Team L keeps `language/tests/` and runs them before it opens a pull request.

## Commit format

Write `type: short message`. The types are `feat`, `fix`, `docs`, `test`, `chore` and `exp`.

## Code rules

1. Packages import only `uc_core`. They never import each other.
2. Write type hints everywhere.
3. Mark tests that load models with `@pytest.mark.slow`. Run them with `uv run pytest -m slow`.
4. Write code that explains itself. Choose names that state the job. Write no comments and no docstrings.
5. Nest control flow at most 3 levels deep. Extract a function when a block grows deeper.
6. Write each rule once (DRY). Put shared constants in `uc_core` or in the package `config.py`.
7. Record the reason for a rule in `docs/`, not in the code. Reviewers check rules 4 and 5.

## Data rules

1. Keep `data/` and `models/` out of git.
2. Use participant IDs. Never use names in file names.
3. Keep the ID-to-name key outside the repository.

## How to add an experiment

1. Write a config in `configs/`, for example `configs/nli-threshold-sweep.yaml`.
2. Run the stage with `--config` and an `--out` folder, for example `uv run uc-language nli --config configs/nli-threshold-sweep.yaml --out experiments/<date>-nli-threshold-sweep`.
3. Commit the config and the small metrics files. Git ignores large outputs.
   A post hoc analysis without a CLI command may live as one script in its run folder.
4. Write the findings in `docs/design/evaluation-plan.md`.

Never edit a finished run folder. Change the config to change the experiment.
