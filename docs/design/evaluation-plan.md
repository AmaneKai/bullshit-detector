# Evaluation plan

The plan defines metrics, baselines and validation. The team writes findings here after each experiment.

## Metrics

| Branch | Metrics |
|---|---|
| Voice | MAE, Pearson r, R² against the aggregated rater score |
| Language | Accuracy, per-class F1, weighted kappa against human tags |
| Rater agreement | Weighted Cohen's kappa |
| Fusion | Ablation table: audio-only, text-only, fused |

## Baselines

Each model ships with its baseline in the same package.

1. Voice: the mean baseline predicts the mean label of the training participants.
2. Language: sentence-embedding similarity, with an optional identifier-overlap check.

## Validation

1. Voice: leave-one-participant-out cross-validation. Each fold holds out all clips of one participant.
2. Voice: compare results with and without normalization by round 1 statistics.
3. Language: sweep the entailment threshold on claims with human tags.
4. Study: compare round 1 against round 2 for each participant.

## What counts as success

The team defines the thresholds before the final evaluation. Provisional criteria:

1. The voice model beats the mean baseline on MAE in leave-one-participant-out.
2. NLI agrees with human tags better than the baseline does. If not, the baseline replaces NLI.
3. Round 2 scores exceed round 1 scores for most participants.

With 4 to 5 participants, the team reports effects as evidence. It does not claim significance.

## Experiment backlog

1. E1: NLI gate. Sweep the threshold. Compare `xsmall` with a larger checkpoint.
2. E2: Voice features on a pilot recording. Check that all three emotion dimensions appear.
3. E3: Ridge harness on simulated data. Check the mean baseline.
4. E4: Speaker normalization on and off.
5. E5: Pilot session with one volunteer.
6. E6: Full study, annotation, kappa and final evaluation.

## Findings

No experiment has run yet.
