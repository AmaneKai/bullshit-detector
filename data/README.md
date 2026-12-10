# data/

Git ignores this folder, except this file. Recordings are personal data.

| Folder | Content |
|---|---|
| `raw/` | Full session recordings, before cutting |
| `keys/` | Answer keys: `<program_id>.yaml` |
| `interim/` | Transcripts, claims, NLI scores, Confidence |
| `labels/` | Rater scores, claim tags |

Each branch keeps its clips in its own folder: `language/clipped/` and `voice/clipped/`. Git ignores both.

Rules:

1. Use participant IDs such as `P01`. Never use names in file names.
2. Keep the ID-to-name key outside the repository.
3. Delete raw audio after annotation, unless the participant consents otherwise.
