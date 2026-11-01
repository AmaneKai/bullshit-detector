# Project rules

This is a research repository. Follow these rules in every session.

1. Do not run `git add`, `git commit`, `git push`, or any command that rewrites history. Read-only git is allowed. The team commits by hand.
2. Do not add attribution lines for any assistant in any file.
3. Do not create or update any file that records AI usage.
4. Do not build a web app, API server, database, Docker image or CI pipeline.
5. Do not download models during initialization. Models download on first use.
6. Do not store audio, transcripts or participant data in git.
7. Ask before you add any dependency that `docs/README.md` or the package `pyproject.toml` files do not list.

## Conventions

- Use the fixed vocabulary: participant, round, clip, claim, answer key, Confidence, Unsupported Level, Bullshit Score, rater, annotator. Use no synonyms.
- Packages import only `uc_core`. They never import each other.
- A change to a table contract needs a decision file in `docs/decisions/`.
- Follow the style rules in `docs/CONTRIBUTING.md` for every file in `docs/`.
- Run `uv run ruff check` and `uv run pytest` before you finish.
