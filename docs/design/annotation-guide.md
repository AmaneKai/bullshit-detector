# Annotation guide

Annotators tag claims. Raters score confidence. The two groups work separately.

## Claim tags

An annotator compares each claim with the answer key of its program. The annotator assigns one tag.

| Tag | Use when |
|---|---|
| `supported` | The answer key states or clearly implies the claim. |
| `unsupported` | The answer key does not address the claim. |
| `contradicted` | The answer key states the opposite. |

Warning: tag each claim against the answer key, not against your own knowledge of the code.
Warning: a hedged claim is still a claim. Tag it by content, not by tone.

Steps:

1. Read the answer key for the program.
2. Read the claim. Do not listen to the audio.
3. Assign one tag.
4. Check the code when the claim looks true but the key does not mention it. Mark `missing_from_key` in the sheet.
5. Write the tag in your sheet. `uc-language collect-tags` turns the sheets into `claim_human`.

A claim marked `missing_from_key` keeps the tag `unsupported`.
The team adds the missing fact to the answer key and runs experiment E1 again.
The `missing_from_key` mark stays in the annotation sheet. It is not a column of `claim_human`.

Disagreements:

1. Two annotators tag every claim.
2. A third annotator tags each claim on which the first two disagree.
3. The majority tag becomes the final tag.
4. The team reports how often the first two annotators disagreed.

## Confidence rating

The study did not recruit raters. This section describes a future rater study.

A rater listens to a clip and scores how confident the speaker sounds. The scale is 1 to 5.

| Score | Meaning |
|---|---|
| 1 | Very hesitant |
| 2 | Hesitant |
| 3 | Neutral |
| 4 | Confident |
| 5 | Very confident |

Steps:

1. Listen to the audio only. Do not read the transcript.
2. Score the speaker's confidence, not the correctness of the content.
3. Write the score with your rater ID. Decision 0003 explains how to add the `ratings` table back.

## Agreement checks

1. Compute weighted Cohen's kappa for each pair of raters, once a rater study runs.
2. Compute agreement between annotators (`uc-language collect-tags`) and between annotators and NLI (`uc-language nli`).
3. Discuss disagreements. Revise this guide when a rule is unclear.

The number of raters and annotators is an open decision.
