#import "../common.typ": todo, add, del

= Results and Analysis
== Data
The 12 clips hold 38.6 minutes of speech and 247 claims: P01 18 claims in 3.5 minutes, P02 121 in 15.0, P03 46 in 7.7, P04 30 in 6.0 and P05 32 in 6.4. P01, P04 and P05 explained the easy program first; P02 and P03 began with the hard one. P02 produced almost half of all claims, so pooled results lean toward P02. Participants made about 7.8 claims per minute on the easy program but only 4.9 on the hard one, likely because hard answers had more pauses and fragments.

== Agreement between annotators
A1 and A2 gave the same label to 61.1% of the 247 claims, with Cohen's $kappa = 0.31$, which is _fair_ on the Landis and Koch scale @landis1977kappa. On the binary question that $U$ uses, supported or not, they agreed on 66.4% ($kappa = 0.33$). A3 tagged the 96 disagreements. In 5 of them all three labels differed, so those claims have no final label. Of the remaining 242 claims, 132 (55%) are supported, 97 (40%) unsupported and 13 (5%) contradicted. A1 or A2 marked 77 claims as missing from the key.

== NLI against human labels (RQ1#del[, RQ2])
@tab:nli compares both methods with the final human labels.

#figure(
  table(
    columns: (auto, auto, auto, auto, auto),
    align: center,
    stroke: 0.4pt,
    table.header([*Method*], [*Acc.*], [*Kappa*], [*Bin. kappa*], [*False unsup.*]),
    [NLI, $tau = 0.5$], [.459], [.182], [.359], [.432],
    [NLI, $tau = 0.3$], [.471], [.189], [.363], [.394],
    [NLI, $tau = 0.1$], [.517], [.209], [.375], [.280],
    [NLI, $tau = 0.05$], [.496], [.146], [.284], [.265],
    [NLI, $tau = 0.1$, no "does not" rule], [.558], [.238], [.385], [.220],
    [TF-IDF (threshold 0.1)], [.612], [.293], [.301], [.515],
    [Always "supported"], [.545], [.000], [.000], [.000],
    [Random forest (post hoc)], [.710], [.504], [.588], [.204],
    table.hline(stroke: 0.4pt),
    [A1 vs. A2 (247 claims)], [.611], [.311], [.334], [—],
  ),
  caption: [Agreement with the final human labels on 242 claims.],
) <tab:nli>

*#del[RQ1.]#add[Agreement.]* NLI agreed only weakly with the annotators. Its best threshold, $tau = 0.1$, reached $kappa = 0.21$, and its three-class accuracy (.517) was below that of always answering "supported" (.545). It did better on the binary question ($kappa = 0.38$, accuracy .690).

*#del[RQ2.]#add[Against the baseline.]* On the three-class $kappa$ that we selected on, NLI did not beat TF-IDF (0.21 against 0.29), which rejects our hypothesis. The order reverses on the binary question (0.38 against 0.30). TF-IDF never predicts "contradicted", and it rejected 52% of the claims that humans supported, against 28% for NLI.

*Error analysis.* The largest error is "contradicted". NLI gave this label to 64 claims, while humans did so for 13, and only 4 overlap ($F_1 = 0.10$). One cause is the "does not" statements: "it is being called in main with print highest" was labeled contradicted by NLI and supported by humans. Turning the rule off raised $kappa$ from 0.21 to 0.24. NLI also misses loose paraphrases (@fig:nli-example).

*Learned combination (post hoc).* The random forest reached $kappa = 0.50$ on three labels and 0.59 on supported or not (range over seeds 0.57 to 0.62), which is _moderate_ agreement. Its Unsupported Level per clip correlated $r = 0.91$ with the human one, against 0.55 for the NLI rule, and it kept the human direction: mean $U$ of .27 on the easy program and .33 on the hard one. Without the NLI scores it reached 0.52 and with only them 0.30, so NLI adds a modest amount. Removing claim length, which partly reflects how Whisper and the splitter cut sentences, left $kappa$ at 0.60. Held out by program instead of by person, the forest reached 0.47 (0.44 to 0.51): above the NLI rule on the hard and backup programs, slightly below it on the easy one (0.35 against 0.40). It beats A1 against A2 only because it learns the final labels, which include the tie-breaks.

#add[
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
]

== Unsupported Level, Confidence and Bullshit Score (RQ3)
#figure(
  table(
    columns: (auto, auto, auto, auto, auto, auto, auto),
    align: center,
    stroke: 0.4pt,
    table.header([*Clip*], [*Program*], [$U$ *human*], [$U$ *NLI*], [$U$ *forest*], [$C$], [$B$]),
    [P01_r1], [Easy], [-], [-], [-], [#del[—]#add[.523]], [—],
    [P01_r2], [Hard], [-], [-], [-], [#del[—]#add[.441]], [—],
    [P02_r2], [Hard backup], [-], [-], [-], [#del[—]#add[.413]], [—],
    [P02_r3], [Easy], [-], [-], [-], [#del[—]#add[.535]], [—],
    [P03_r2], [Easy], [-], [-], [-], [#del[—]#add[.363]], [—],
    [P03_r3], [Hard backup], [-], [-], [-], [#del[—]#add[.470]], [—],
    [P04_r1], [Easy], [-], [-], [-], [#del[—]#add[.621]], [—],
    [P04_r2], [Hard], [-], [-], [-], [#del[—]#add[.425]], [—],
    [P05_r1], [Easy], [-], [-], [-], [#del[—]#add[.538]], [—],
    [P05_r2], [Hard], [-], [-], [-], [#del[—]#add[.446]], [—],
  ),
  caption: [Per-clip scores. $U$ NLI uses the rule at $tau = 0.1$ on all 247 claims; $U$ human and $U$ forest use the 242 claims with a final label. $B = C times U$ forest. #del[#todo[Voice team: $C$ per clip.]]#add[$C$ is the held-out voice Confidence; P02\_r1 and P03\_r1 have no voice clip. #todo[$B$ once $U$ forest is final.]]],
) <tab:scores>

By the human labels, $U$ was higher on the hard program than on the easy one for three participants (P01, P02, P05), equal for one (P03) and slightly lower for one (P04). The mean over clips rose from .22 on the easy program to .40 on the hard one. NLI showed the opposite: its $U$ was lower on the hard program for four of the five participants, with means of .46 (easy) and .27 (hard). The forest's $U$ rose on the hard program for two participants (P01, P05), stayed equal for P03 and fell for P02 and P04, so its higher mean on the hard program rests on two participants. The two clips on the hard backup program had high $U$ by all three measures.

#del[#todo[Voice team numbers needed: did $C$ and $B$ go up on the hard program? Report the direction for all five participants (RQ3).]]#add[$C$ was lower on the hard program for four of the five participants (all but P03), with means of .52 (easy) and .44 (hard). By the human labels $U$ rose while $C$ fell, so the two parts of $B$ pull in opposite directions. #todo[Report the direction of $B$ for all five participants once $U$ forest is final.]]

#add[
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

*Reading the Bullshit Score.* By the human labels, P01 and P05 made more unsupported claims on the hard program, and they knew it: both rated their hard explanation a 1. Their unsupported claims look like aware guesses, not honest mistakes. #todo[Add $B$ per clip to this reading once $U$ forest is final.]
]
