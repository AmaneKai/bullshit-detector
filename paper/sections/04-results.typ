#import "../common.typ": todo

= Results and Analysis
== Data
The 12 clips hold 38.6 minutes of speech and 247 claims: P01 18 claims in 3.5 minutes, P02 121 in 15.0, P03 46 in 7.7, P04 30 in 6.0 and P05 32 in 6.4. P01, P04 and P05 explained the easy program first; P02 and P03 began with the hard one. P02 produced almost half of all claims, so pooled results lean toward P02. Participants made about 7.8 claims per minute on the easy program but only 4.9 on the hard one, likely because hard answers had more pauses and fragments.

== Agreement between annotators
A1 and A2 gave the same label to 61.1% of the 247 claims, with Cohen's $kappa = 0.31$, which is _fair_ on the Landis and Koch scale @landis1977kappa. On the binary question that $U$ uses, supported or not, they agreed on 66.4% ($kappa = 0.33$). A3 tagged the 96 disagreements. In 5 of them all three labels differed, so those claims have no final label. Of the remaining 242 claims, 132 (55%) are supported, 97 (40%) unsupported and 13 (5%) contradicted. A1 or A2 marked 77 claims as missing from the key.

== NLI against human labels (RQ1, RQ2)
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

*RQ1.* NLI agreed only weakly with the annotators. Its best threshold, $tau = 0.1$, reached $kappa = 0.21$, and its three-class accuracy (.517) was below that of always answering "supported" (.545). It did better on the binary question ($kappa = 0.38$, accuracy .690).

*RQ2.* On the three-class $kappa$ that we selected on, NLI did not beat TF-IDF (0.21 against 0.29), which rejects our hypothesis. The order reverses on the binary question (0.38 against 0.30). TF-IDF never predicts "contradicted", and it rejected 52% of the claims that humans supported, against 28% for NLI.

*Error analysis.* The largest error is "contradicted". NLI gave this label to 64 claims, while humans did so for 13, and only 4 overlap ($F_1 = 0.10$). One cause is the "does not" statements: "it is being called in main with print highest" was labeled contradicted by NLI and supported by humans. Turning the rule off raised $kappa$ from 0.21 to 0.24. NLI also misses loose paraphrases (@fig:nli-example).

*Learned combination (post hoc).* The random forest reached $kappa = 0.50$ on three labels and 0.59 on supported or not (range over seeds 0.57 to 0.62), which is _moderate_ agreement. Its Unsupported Level per clip correlated $r = 0.91$ with the human one, against 0.55 for the NLI rule, and it kept the human direction: mean $U$ of .27 on the easy program and .33 on the hard one. Without the NLI scores it reached 0.52 and with only them 0.30, so NLI adds a modest amount. Removing claim length, which partly reflects how Whisper and the splitter cut sentences, left $kappa$ at 0.60. Held out by program instead of by person, the forest reached 0.47 (0.44 to 0.51): above the NLI rule on the hard and backup programs, slightly below it on the easy one (0.35 against 0.40). It beats A1 against A2 only because it learns the final labels, which include the tie-breaks.

== Unsupported Level, Confidence and Bullshit Score (RQ3)
#figure(
  table(
    columns: (auto, auto, auto, auto, auto, auto, auto),
    align: center,
    stroke: 0.4pt,
    table.header([*Clip*], [*Program*], [$U$ *human*], [$U$ *NLI*], [$U$ *forest*], [$C$], [$B$]),
    [P01_r1], [Easy], [-], [-], [-], [—], [—],
    [P01_r2], [Hard], [-], [-], [-], [—], [—],
    [P02_r2], [Hard backup], [-], [-], [-], [—], [—],
    [P02_r3], [Easy], [-], [-], [-], [—], [—],
    [P03_r2], [Easy], [-], [-], [-], [—], [—],
    [P03_r3], [Hard backup], [-], [-], [-], [—], [—],
    [P04_r1], [Easy], [-], [-], [-], [—], [—],
    [P04_r2], [Hard], [-], [-], [-], [—], [—],
    [P05_r1], [Easy], [-], [-], [-], [—], [—],
    [P05_r2], [Hard], [-], [-], [-], [—], [—],
  ),
  caption: [Per-clip scores. $U$ NLI uses the rule at $tau = 0.1$ on all 247 claims; $U$ human and $U$ forest use the 242 claims with a final label. $B = C times U$ forest. #todo[Voice team: $C$ per clip.]],
) <tab:scores>

By the human labels, $U$ was higher on the hard program than on the easy one for three participants (P01, P02, P05), equal for one (P03) and slightly lower for one (P04). The mean over clips rose from .22 on the easy program to .40 on the hard one. NLI showed the opposite: its $U$ was lower on the hard program for four of the five participants, with means of .46 (easy) and .27 (hard). The forest's $U$ rose on the hard program for two participants (P01, P05), stayed equal for P03 and fell for P02 and P04, so its higher mean on the hard program rests on two participants. The two clips on the hard backup program had high $U$ by all three measures.

#todo[Voice team numbers needed: did $C$ and $B$ go up on the hard program? Report the direction for all five participants (RQ3).]
