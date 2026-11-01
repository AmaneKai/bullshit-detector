# data/

Git ignores this folder, except this file and the `.gitkeep` files. Recordings are personal data.

| Folder | Content |
|---|---|
| `raw/` | Audio recordings: `<participant_id>_r<round>.wav` |
| `keys/` | Answer keys: `<program_id>.yaml` |
| `interim/` | Transcripts, claims, features |
| `labels/` | Rater scores, claim tags |

Rules:

1. Use participant IDs such as `P01`. Never use names in file names.
2. Keep the ID-to-name key outside the repository.
3. Delete raw audio after annotation, unless the participant consents otherwise.
