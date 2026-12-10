#import "../common.typ": todo, add, del
#import "@preview/fletcher:0.5.8": diagram, node, edge

= Methodology <sec:method>
The system has two independent branches that meet at one multiplication (@fig:pipeline). The language branch measures _what_ is said, and the voice branch measures _how_ it is said. Neither branch reads the other's output, so a signal is never counted twice.

#figure(
  placement: top,
  scope: "parent",
  diagram(
    spacing: (6mm, 5mm),
    node-stroke: 0.5pt,
    node-corner-radius: 2pt,
    edge-stroke: 0.5pt,
    node((0, 1), align(center)[Zoom\ recording], name: <rec>),
    node((1, 1), align(center)[Clip per\ round], name: <clip>),
    node((2, 0), [Whisper], name: <asr>),
    node((3, 0), [Claims], name: <claims>),
    node((4, 0), align(center)[NLI vs.\ answer key], name: <nli>),
    node((5, 0), align(center)[Unsupported\ Level $U$], name: <u>),
    node((2, 2), align(center)[Acoustic\ features], name: <ac>),
    node((3, 2), align(center)[Emotion\ (A, D, V)], name: <emo>),
    node((4, 2), align(center)[Confidence\ model], name: <cm>),
    node((5, 2), align(center)[Confidence\ $C$], name: <c>),
    node((6, 1), align(center)[$B = C times U$], name: <b>, fill: luma(235)),
    edge(<rec>, <clip>, "-|>"),
    edge(<clip>, <asr>, "-|>"),
    edge(<asr>, <claims>, "-|>"),
    edge(<claims>, <nli>, "-|>"),
    edge(<nli>, <u>, "-|>"),
    edge(<clip>, <ac>, "-|>"),
    edge(<ac>, <emo>, "-|>"),
    edge(<emo>, <cm>, "-|>"),
    edge(<cm>, <c>, "-|>"),
    edge(<u>, <b>, "-|>"),
    edge(<c>, <b>, "-|>"),
  ),
  caption: [Pipeline overview. The language branch (top) and the voice branch (bottom) read the same clips and meet only at the Bullshit Score.],
) <fig:pipeline>

== Study design and data collection
Five participants (P01–P05), university students who had taken introductory programming courses in C, each joined one recorded Zoom session between November 18 and 23, 2026. Sessions lasted 29 to 46 minutes. A facilitator followed a fixed script. In each round, the facilitator posted an image with a short problem statement and a C solution written by our team. The participant had up to four minutes to read it while sharing their screen, then explained the code line by line. The rules were: English only; no AI tools, IDE, compiler or web search; and no direct admissions such as "I don't know". Participants who were unsure were asked to give their best explanation instead. This rule creates the pressure to bluff that the study needs. On hard programs, the facilitator could ask one to three follow-up questions about specific lines, and did not correct mistakes.

Each participant explained one easy and one hard program (@tab:programs). The order was counterbalanced: P01, P04 and P05 went from easy to hard, and P02 and P03 from hard to easy. A participant who did well on the hard program could receive the hard backup as an extra round; P02 and P03 did. The easy backup was prepared but never used. Because backups were assigned by performance, we report backup answers separately. After each round, the participant rated four statements on a 1–5 Likert scale#del[, including how confident they were that their explanation was correct]#add[: how sure they were that their explanation was correct (Q1) and that they understood the problem (Q2), and how hard it was to understand the specifications (Q3) and the solution (Q4)].

#figure(
  table(
    columns: (auto, 1fr, auto),
    align: (left, left, center),
    stroke: 0.4pt,
    table.header([*Program*], [*What the code does*], [*Answers*]),
    [Highest Score (easy)], [Finds the highest score in an array and its first index], [5],
    [Two Paths (hard)], [Prints 8 steps of the Collatz sequence from 7, using bit operations instead of `if` and `%`], [5],
    [Hello World (hard backup)], [Prints "Hello World" by decoding a 64-bit constant one hexadecimal digit at a time], [2],
  ),
  caption: [Programs used in the study.],
) <tab:programs>

From each recording we cut one clip per round, keeping only the participant's explanation and answers to follow-up questions. We removed facilitator speech, the silent reading time and the Likert questions. We located the cut points in a timestamped transcript of the whole session and checked each cut against it, so that every clip starts and ends on the participant's own words. When a participant restarted an answer, we kept only the restart. This produced 12 clips with 38.6 minutes of speech.

== Language branch: Unsupported Level
No model is trained in this branch.

*Transcription.* Whisper `base.en` @radford2022whisper transcribes each clip with word timestamps. We give it a prompt containing filler words so that hesitations such as "um" are kept rather than smoothed away.

*Claims.* A rule-based splitter cuts the transcript at sentence ends, removes filler words, and drops questions, fragments under four words, and non-claims such as "let me think" or "I'm not sure". Every remaining sentence is one claim. The 12 clips gave 247 claims.

*Answer key.* For each program we wrote an answer key by hand: 8 to 13 short, plain facts about the code, such as "The loop starts at index 1, because index 0 is already the highest so far", and 2 or 3 statements of what the code does _not_ do, such as "It does not sort the array".

*NLI check.* We use a DeBERTa-v3-large NLI model trained on MultiNLI, FEVER, ANLI, LingNLI and WANLI (`MoritzLaurer/DeBERTa-v3-large-mnli-fever-anli-ling-wanli`) @laurer2024 @he2023debertav3 without fine-tuning. For each claim, every key fact is a premise and the claim is the hypothesis. We add one more premise that joins all facts, so a claim that summarizes several facts can still be entailed. The model returns $p_"entail"$, $p_"neutral"$ and $p_"contra"$ for each pair. A claim is labeled in this order:

+ _contradicted_ if a "does not" statement contradicts it with $p_"contra" >= 0.8$;
+ _supported_ if some fact entails it with $p_"entail" >= tau$;
+ _contradicted_ if some premise contradicts it with $p_"contra" >= 0.5$;
+ _unsupported_ otherwise.

Take the first claim of P01's first answer. The model finds no entailing premise, so NLI labels the claim unsupported (@fig:nli-example), although the annotators labeled it supported.

#figure(
  diagram(
    spacing: (4mm, 5mm),
    node-stroke: 0.5pt,
    node-corner-radius: 2pt,
    edge-stroke: 0.5pt,
    node((0, 1.5), width: 22mm, align(left)[#text(size: 7pt)[Claim: "it loops to the array and finds the highest score inside the grade array"]], name: <cl>),
    node((1, 0), width: 34mm, align(left)[#text(size: 7pt)["The loop starts at index 1 ..." \ $p_"entail" = 0.00$]], name: <f1>),
    node((1, 1), width: 34mm, align(left)[#text(size: 7pt)["It prints the highest score ..." \ $p_"entail" = 0.00$]], name: <f2>),
    node((1, 2), width: 34mm, align(left)[#text(size: 7pt)[All facts joined \ $p_"entail" = 0.02$]], name: <f3>),
    node((1, 3), width: 34mm, align(left)[#text(size: 7pt)[#raw("\"It does not sort the array\"") \ $p_"contra" = 0.04$]], name: <f4>),
    node((2, 1.5), width: 22mm, align(center)[#text(size: 6.5pt, hyphenate: false)[*unsupported* \ no premise entails it]], fill: luma(235), name: <out>),
    edge(<cl>, <f1>, "-|>"),
    edge(<cl>, <f2>, "-|>"),
    edge(<cl>, <f3>, "-|>"),
    edge(<cl>, <f4>, "-|>"),
    edge(<f1>, <out>, "-|>"),
    edge(<f2>, <out>, "-|>"),
    edge(<f3>, <out>, "-|>"),
    edge(<f4>, <out>, "-|>"),
  ),
  caption: [One claim checked against four of the eleven premises of its key (real scores, $tau = 0.5$). The best $p_"entail"$ over all premises is 0.02.],
) <fig:nli-example>

The Unsupported Level of a clip is

$ U = (\#"claims not supported") / (\#"all claims"). $ <eq:u>

"Unsupported" means not entailed by the key. It does not mean wrong: a correct claim that the key does not cover is also unsupported. We never ask the model whether the code is correct.

== Voice branch: Confidence
The voice branch uses audio only, so that it does not reuse the transcript. #add[It uses one easy and one hard clip per participant (10 clips); for P02 and P03 the hard clip is the hard backup. ]For each clip it computes two groups of features. _Acoustic features_ come from #del[librosa @mcfee2015librosa]#add[Parselmouth @jadoul2018parselmouth]: response latency, #del[speaking time, the number, total length and longest of the pauses, the voiced fraction, pitch mean, spread (in Hz and semitones) and range]#add[the share of time paused, pauses per minute, the mean and longest pause, the voiced fraction, pitch mean, spread and range in semitones], intensity mean and spread, and the means of 12 MFCCs. _Emotion features_ come from the Wav2Vec2 model of Wagner et al. @wagner2023dawn, which predicts arousal, dominance and valence for each 1-second window. We summarize each dimension by its mean and standard deviation over the clip. The Confidence model is a ridge regression @hoerl1970ridge trained on 10-second segments of each clip's speaking span. Each segment is described by 16 of the features above; latency and the MFCC means are left out. Every feature is z-scored within each participant across both of their clips, which removes differences between voices without using labels. As no audio-only confidence ratings were collected, the round serves as a proxy label (easy = 1, hard = 0); the participants' self-ratings are used only afterwards, to check the model's output. Each clip carries equal weight in training. We use leave-one-participant-out cross-validation: the model is trained on four participants and scores the fifth. The ridge penalty is chosen from ${0.1, 1, 10, 100}$ by an inner leave-one-participant-out loop over the training participants only. A clip's Confidence is the mean of its segment scores, #add[each ]clipped to $[0, 1]$, so every value passed to late fusion is a held-out prediction. We report the clip-level mean absolute error #add[(MAE) ]against a constant baseline of 0.5, the mean training label, as every participant contributes one easy and one hard clip with equal weight. Because features are normalized per speaker, Confidence is relative to the speaker#del[: a value above 0.5 means a clip sounds more confident than that participant's average, otherwise label as less confident]#add[: it compares a clip with the same speaker's other clip, not with other speakers].

== Fusion
The Bullshit Score of a clip is
$ B = C times U, $ <eq:b>
where $C in [0, 1]$ is Confidence. $B$ is continuous and uncalibrated, so we use it to rank and compare answers, not to classify them. Only a confident speaker with unsupported claims gets a high $B$. A confident and supported speaker, an unsure and unsupported one, and an unsure and supported one all get a low $B$, so we always report $C$ and $U$ beside it.


== Annotation
Two annotators (A1 and A2) independently tagged all 247 claims as supported, unsupported or contradicted against the answer key, using the same three labels as the NLI check. They judged the claim text against the key, and could open the session recording to resolve unclear transcriptions. When a claim looked true but the key did not mention it, they marked it "missing from key" and kept the tag unsupported. A third annotator (A3) tagged only the claims on which A1 and A2 disagreed, and the majority tag became the final label. We measure agreement between A1 and A2 with Cohen's kappa @cohen1960kappa and read it on the Landis and Koch scale @landis1977kappa.

== Evaluation
*RQ1#del[ and RQ2].* We compare the NLI labels with the final human labels using accuracy, per-class F1 and Cohen's kappa. Because $U$ only separates supported from not supported, we also report binary accuracy and kappa, the false-unsupported rate (human supported, NLI not) and the false-supported rate (human not supported, NLI supported). We sweep the entailment threshold $tau$ over 0.5, 0.3, 0.1 and 0.05 and keep the value with the highest kappa. As a baseline, TF-IDF @pedregosa2011sklearn labels a claim supported when its cosine similarity to some key fact reaches a threshold, swept over 0.1 to 0.4. The agreement between A1 and A2 is a reference point for how hard the task is.

*Post hoc: learned combination.* After the human labels were in, we trained a random forest @breiman2001forest, using scikit-learn @pedregosa2011sklearn, to predict the final label from seven numbers per claim: the highest and mean $p_"entail"$, the highest $p_"contra"$ and $p_"neutral"$ over the key facts, the highest $p_"contra"$ of the "does not" statements, the TF-IDF similarity #del[andgg]#add[and] the claim length in words. We held out one participant at a time, so every prediction comes from a model that never saw that participant, and averaged over 10 random seeds. This analysis was not planned, so we report it separately. Because it matched the human labels best, its $U$ (from seed 0) is the one we use for the Bullshit Score.

#add[*RQ2.* We also check whether each held-out participant's easy clip scores above their hard clip, and report the segment AUC: the chance that a random easy segment scores above a random hard one. Cohen's $d$ between each participant's hard and easy segments shows which features change.]

*RQ3.* We compare $U$, $C$ and $B$ between the easy and the hard program within each participant. With five participants, we report the direction and size of differences and make no claims of statistical significance.

#add[*Post hoc: self-ratings.* After computing the scores, we compare them with the self-ratings: Q1 and Q2 averaged into _self-rated confidence_, Q3 and Q4 into _self-rated difficulty_. A high $B$ with low self-rated confidence suggests the speaker knew the answer was weak; with high self-rated confidence, an honest mistake. The ratings are never an input to $C$, $U$ or $B$.]

== Ethical considerations
Participants joined voluntarily through a sign-up form with a data privacy notice and confirmed consent to recording at the start of each session. The facilitator told them that pauses were fine and offered to explain the hard solutions afterwards. Recordings stay in a restricted team folder, and all files and sheets use participant IDs only. The Bullshit Score is reported as evidence of a possible bluff, never as a judgment of a person.
