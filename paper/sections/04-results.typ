#import "../common.typ": todo

= Results and Analysis
== Data
@tab:data summarizes the data. P02 produced almost half of all claims, so pooled results lean toward P02. Participants made 7.8 claims per minute on the easy program but 4.9 on the hard one.

#figure(
  table(
    columns: (auto, auto, auto, auto, auto),
    align: center,
    stroke: 0.4pt,
    table.header([*Participant*], [*Order*], [*Clips*], [*Speech (min)*], [*Claims*]),
    [P01], [Easy → Hard], [2], [3.5], [18],
    [P02], [Hard → Hard backup → Easy], [3], [15.0], [121],
    [P03], [Hard → Easy → Hard backup], [3], [7.7], [46],
    [P04], [Easy → Hard], [2], [6.0], [30],
    [P05], [Easy → Hard], [2], [6.4], [32],
    [*Total*], [], [*12*], [*38.6*], [*247*],
  ),
  caption: [Participants, clips and claims.],
) <tab:data>

== Agreement between annotators
A1 and A2 gave the same label to 61.1% of the 247 claims, with Cohen's $kappa = 0.31$, which is _fair_ on the Landis and Koch scale @landis1977kappa. On the binary question that $U$ uses, supported or not, they agreed on 66.4% ($kappa = 0.33$). A3 tagged the 96 disagreements. In 5 of them all three labels differed, so those claims have no final label. The remaining 242 claims are 55% supported, 40% unsupported and 5% contradicted.

== NLI against human labels (RQ1)
@tab:nli compares both methods with the final human labels.

#figure(
  table(
    columns: (auto, auto, auto, auto, auto),
    align: center,
    stroke: 0.4pt,
    table.header([*Method*], [*Acc.*], [*Kappa*], [*Bin. kappa*], [*False unsup.*]),
    [NLI, $tau = 0.5$], [.459], [.182], [.359], [.432],
    [NLI, $tau = 0.1$], [.517], [.209], [.375], [.280],
    [NLI, $tau = 0.1$, no "does not" rule], [.558], [.238], [.385], [.220],
    [TF-IDF (threshold 0.1)], [.612], [.293], [.301], [.515],
    [Random forest (post hoc)], [.710], [.504], [.588], [.204],
    table.hline(stroke: 0.4pt),
    [A1 vs. A2 (247 claims)], [.611], [.311], [.334], [—],
  ),
  caption: [Agreement with the final human labels on 242 claims.],
) <tab:nli>

*RQ1.* NLI agreed only weakly with the annotators: at its best threshold, $tau = 0.1$, $kappa$ was 0.21, below TF-IDF (0.29), which rejects our hypothesis. On the binary question the order reverses (0.38 against 0.30); TF-IDF rejected 52% of the claims humans supported, against 28% for NLI.

*Error analysis.* The largest error is "contradicted". NLI gave this label to 64 claims, while humans did so for 13, and only 4 overlap ($F_1 = 0.10$). One cause is the "does not" statements: "it is being called in main with print highest" was labeled contradicted by NLI and supported by humans. Turning the rule off raised $kappa$ from 0.21 to 0.24. NLI also misses loose paraphrases: P01's "it loops to the array and finds the highest score" reached $p_"entail" = 0.02$.

*Learned combination (post hoc).* The random forest reached $kappa = 0.50$ on three labels and 0.59 on supported or not (range over seeds 0.57 to 0.62), which is _moderate_ agreement. Its Unsupported Level per clip correlated $r = 0.91$ with the human one, against 0.55 for the NLI rule. Without the NLI scores it reached 0.52, so NLI adds a modest amount. Without claim length it stayed at 0.60. Held out by program instead of by person, it reached 0.47, still above the NLI rule. It beats A1 against A2 only because it learns the final labels, which include the tie-breaks.

== Voice branch: Confidence (RQ2)
The 10 voice clips gave 197 segments of about 10 s.

*What changes with difficulty.* Five features moved the same way for all five participants. On the hard program, they spoke more quietly (mean Cohen's $d = -0.88$ for intensity), paused for a larger share of the time ($d = 0.84$), had less voiced speech ($d = -0.76$), and made longer pauses ($d = 0.63$ for the longest pause and $0.59$ for the mean pause).

*Held-out Confidence.* The model scored the easy clip above the hard clip for four of five participants (@tab:scores). The exception was P03, with .36 on the easy clip and .47 on the hard one. The clip MAE was .461, slightly below the .500 of the constant baseline, and $C$ correlated with the label at $r = 0.53$. The segment AUC was 0.64 overall and ranged from 0.40 (P03) to 0.87 (P04).

#figure(
  placement: auto,
  image("../figures/ridge-weights.svg", width: 100%),
  caption: [Ridge weights of the voice model fitted to all five participants ($alpha = 100$). Blue bars raise Confidence; orange bars lower it.],
) <fig:ridge>

*What the model uses.* Louder speech, more positive valence and more voiced speech raised $C$ (@fig:ridge); higher pitch, more pausing and higher arousal lowered it. The weights show what the model relies on, not what causes confidence.

== Unsupported Level, Confidence and Bullshit Score (RQ3)
#figure(
  table(
    columns: (auto, auto, auto, auto, auto, auto, auto),
    align: center,
    stroke: 0.4pt,
    table.header([*Clip*], [*Program*], [$U$ *human*], [$U$ *NLI*], [$U$ *forest*], [$C$], [$B$]),
    [P01_r1], [Easy], [.33], [.78], [.22], [.523], [.12],
    [P01_r2], [Hard], [.63], [.56], [.50], [.441], [.22],
    [P02_r2], [Hard backup], [.73], [.54], [.68], [.413], [.28],
    [P02_r3], [Easy], [.34], [.66], [.56], [.535], [.30],
    [P03_r2], [Easy], [.00], [.33], [.00], [.363], [.00],
    [P03_r3], [Hard backup], [.58], [.55], [.68], [.470], [.32],
    [P04_r1], [Easy], [.44], [.44], [.56], [.621], [.35],
    [P04_r2], [Hard], [.42], [.17], [.42], [.425], [.18],
    [P05_r1], [Easy], [.00], [.09], [.00], [.538], [.00],
    [P05_r2], [Hard], [.38], [.24], [.19], [.446], [.08],
  ),
  caption: [Per-clip scores. $U$ NLI uses the rule at $tau = 0.1$ on all 247 claims; $U$ human and $U$ forest use the 242 claims with a final label. $C$ is the held-out voice Confidence. For P02 and P03 the hard backup is the hard answer; their main hard clips are not shown. $B = C times U$ forest.],
) <tab:scores>

By the human labels, $U$ rose on the hard program for four participants, with means of .22 (easy) and .55 (hard). The NLI rule did not reproduce this (.46 against .41, higher for two of five); the forest did (.27 against .49, four of five).

$C$ was lower on the hard program for four of the five participants (all but P03), with means of .52 (easy) and .44 (hard). By the human labels $U$ rose while $C$ fell, so the two parts of $B$ pull in opposite directions.

#figure(
  table(
    columns: (auto, auto, auto),
    align: center,
    stroke: 0.4pt,
    table.header([*Score*], [*Higher on hard*], [*AUC*]),
    [Audio only: $C$], [1 of 5], [.20],
    [Text only: $U$ forest], [4 of 5], [.72],
    [Fused: $B$], [3 of 5], [.60],
    [Text only: $U$ human], [4 of 5], [.92],
    [Fused with $U$ human], [4 of 5], [.72],
  ),
  caption: [Fusion ablation: how many participants score higher on the hard clip, and the AUC for hard against easy clips (0.5 is chance).],
) <tab:ablation>

*RQ3.* $B$ rose on the hard program for three of five participants (mean .15 to .22), and for four with the human $U$ (.13 to .24). P03's hard clip shows the pattern we set out to detect: confident speech (.47) with mostly unsupported claims ($U = .68$), $B = .32$. Scored alone (@tab:ablation), Confidence points the other way (AUC .20), so the fused score falls below text alone (.60 against .72). With our own clips and the main hard program for everyone, $B$ rose for only two of five.

== Self-ratings after each answer (post hoc)
#figure(
  table(
    columns: 5,
    align: center,
    stroke: 0.4pt,
    table.header([*Participant*], [*Q1*], [*Q2*], [*Q3*], [*Q4*]),
    [P01], [4 / 1], [5 / 2], [1 / 4], [1 / 5],
    [P02], [5 / 4], [5 / 4], [1 / 3], [1 / 3],
    [P03], [5 / 3], [5 / 5], [1 / 1], [1 / 2→5],
    [P04], [5 / 3], [5 / 5], [1 / 2], [1 / 4],
    [P05], [5 / 1], [5 / 2], [1 / 3], [1 / 5],
    table.hline(stroke: 0.4pt),
    [Mean], [4.8 / 2.4], [5.0 / 3.6], [1.0 / 2.6], [1.0 / 4.4],
  ),
  caption: [Self-ratings (1–5) as easy / hard. Q1, Q2: confidence in the explanation and in understanding the problem. Q3, Q4: difficulty of the specifications and of the solution. P03 changed Q4 from 2 to 5 when asked for a manual trace; the mean uses 5.],
) <tab:likert>

*The hard programs felt harder.* All five participants rated the hard program as harder and felt less sure about it (@tab:likert). Self-rated difficulty rose from 1.0 to 3.5 on average and self-rated confidence fell from 4.9 to 3.0, so the difficulty manipulation worked. P03 is a partial exception: they found the hard specification easy (Q3 = 1) and rated their understanding 5.

*Self-rated confidence and $C$.* Over the 10 clips, $C$ rose with self-rated confidence ($r = 0.36$) and fell with self-rated difficulty ($r = -0.49$), mostly because both differ between rounds. The sizes of the drops did not match: P01 and P05 lost the most self-rated confidence (3.0 and 3.5 points), but their $C$ fell by only .08 and .09, while P04's fell by .20 after a 1-point drop. P03 was the only participant who found the hard specification easy, and the only one whose hard answer scored higher.

*Reading the Bullshit Score.* By the human labels, P01 and P05 made more unsupported claims on the hard program, and they knew it: both rated their hard explanation a 1. Their unsupported claims look like aware guesses, not honest mistakes. Their $B$ rose on the hard program (.12 to .22 and 0 to .08). P03 is the opposite case: $B = .32$ on the hard clip, while they rated their understanding 5. Their unsupported claims look like an honest overestimate, not a bluff.

