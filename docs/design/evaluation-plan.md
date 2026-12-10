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
2. Language: TF-IDF word overlap. A claim counts as supported when its cosine similarity to a fact of the answer key reaches the threshold. `uc-language nli` sweeps this threshold too.

## Validation

1. Voice: leave-one-participant-out cross-validation. Each fold holds out all clips of one participant.
2. Voice: normalize features within each participant, without labels.
3. Language: sweep the entailment threshold on claims with human tags.
4. Study: compare the easy and the hard program for each participant.

## What counts as success

The team defines the thresholds before the final evaluation. Provisional criteria:

1. The voice model beats the mean baseline on MAE in leave-one-participant-out.
2. NLI agrees with human tags better than the baseline does. If not, the baseline replaces NLI.
3. Hard-program scores exceed easy-program scores for most participants.

With 4 to 5 participants, the team reports effects as evidence. It does not claim significance.

## Experiment backlog

1. E1: NLI gate. Sweep the threshold on real tagged claims. Compare the large checkpoint with the TF-IDF baseline.
2. E2: Voice features on a pilot recording. Check that all three emotion dimensions appear.
3. E3: Ridge harness on simulated data. Check the mean baseline.
4. E4: Speaker normalization on and off.
5. E5: Pilot session with one volunteer.
6. E6: Full study, annotation, kappa and final evaluation.

## Findings

`notebooks/results.ipynb` shows every result below. Run it with `uv run jupyter lab`.

### Final evaluation on participant data (E6)

1. Annotators A1 and A2 agreed on 61% of 247 claims (kappa 0.31, fair). A3 settled 91 disagreements.
2. NLI at threshold 0.1 reached kappa 0.38 on supported against not supported. TF-IDF reached 0.30.
3. A random forest on NLI and TF-IDF scores reached kappa 0.59, held out by participant.
4. The team built the random forest after seeing the NLI results. The paper reports it as post hoc.
5. Voice Confidence was lower on the hard program for 4 of 5 participants.
6. The Bullshit Score rose on the hard program for 3 of 5 participants.
7. For P02 and P03 the hard backup counts as the hard answer, as decision 0002 allows.

### NLI checkpoint comparison on invented claims

The default NLI checkpoint is now `MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli`.

We wrote 21 claims about three hard programs. For each program, 4 claims were true and 3 were wrong. A claim counted as correct when the best entailment probability across the key facts was at or above 0.5 for a true claim and below 0.5 for a wrong claim.

| Checkpoint | Correct of 21, one fact at a time | Correct of 21, joined key |
|---|---|---|
| `cross-encoder/nli-deberta-v3-xsmall` | 11 | 11 |
| `cross-encoder/nli-deberta-v3-base` | 15 | 14 |
| `MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli` | 18 | 19 |

The claims are invented and the sample is small. The result is a warning, not a measurement. E1 repeats the comparison on real tagged claims.
