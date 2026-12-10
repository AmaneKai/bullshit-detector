#import "../common.typ": todo, add, del

= Discussion
*The task is hard for people.* Two annotators with the same key agreed with only $kappa = 0.31$, because spoken claims are fragmented, often mistranscribed, and often true but absent from the key.

*NLI is not yet a reliable claim checker here.* The model was trained on written sentence pairs. On our spoken claims about code it called many claims contradicted that humans only found unsupported, and plain word overlap matched the three-class labels better. NLI was still better at separating supported from not supported, which is all that $U$ needs, but its binary $kappa$ of 0.38 is too low to judge a single speaker.

*Difficulty.* The human labels point in the direction we expected, with more unsupported claims on hard programs. NLI reversed that direction. A study that relied on NLI alone would therefore have drawn the wrong conclusion about difficulty, so $U$ from NLI should not be used without a human check. A small model trained on the NLI and TF-IDF scores fixed much of this on held-out participants, mostly by learning from the labels; the NLI scores added a modest amount over word overlap and claim length. Because it was built after seeing the labels and on only 242 claims, it needs confirmation on new participants.

#add[*Voice.* Every participant paused more and spoke more quietly on the hard program, and the model used this to order four of five participants correctly. But trained on the round, it learns what a hard round sounds like, not how confident a speaker sounds to a listener. This works against the Bullshit Score: giving hard rounds a low $C$ also lowers $B$ on the answers where bluffing is most likely.]

*Implications.* A claim checker is only as good as its answer key. A claim that is true but missing from the key counts as unsupported for both humans and NLI. A1 or A2 marked 77 of 247 claims (31%) as missing from the key; of those with a final label, 37 ended as supported, 37 as unsupported and 2 as contradicted. In practice, an instructor would need to grow the key from real student answers, much as test cases grow from real bugs.

*Intended use.* The score should guide a tutor, not judge: a confident answer with unsupported claims gets a probing question about one claim, a hesitant one a hint, a supported one silence. It should never be used to accuse or grade a speaker, because it says only that the claims were not backed by the key.

== Limitations
*Sample size.* Five participants and 12 clips give low statistical power. One participant produced almost half of the claims. Results describe this sample only.

*Task validity.* The ban on "I don't know" creates a laboratory bluff, which may sound different from a real one.

*NLI validity.* The NLI model was trained on written sentence pairs. Our claims are spoken, disfluent and about code, and Whisper sometimes mishears technical words. A claim can be correct and still unsupported when the key does not cover it.

*Hedging loophole.* Hedged speech may lower both Confidence and the number of claims, so $B$ can understate a bluff.

*Threshold selection.* We chose the NLI threshold on the same 242 claims we evaluated it on, which makes the NLI result slightly optimistic.

*Few programs.* There were only three programs. Held out by program, the forest fell from $kappa = 0.59$ to 0.47, so a new program or answer key would likely lower its agreement.

*Annotator independence.* The annotators are members of the research team and know the purpose of the study. They could open the session recordings, so tone of voice and the speaker's identity may have affected some tags.

#add[*Voice labels and self-ratings.* The voice model learned the round, not listener ratings, and for P02 and P03 its hard clip is a different program. Each self-rating is one item given after the answer, so it may reflect how the answer went.]

*Recording conditions.* Participants joined from their own devices, so microphones, rooms and distance to the microphone differed. Intensity is therefore not comparable between participants.
