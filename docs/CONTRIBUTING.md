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
2. Run `uv sync --all-packages`.
3. Run `uv run pytest` and `uv run ruff check`.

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
