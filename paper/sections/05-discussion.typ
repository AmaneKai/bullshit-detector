#import "../common.typ": todo

= Discussion
*The task is hard, and NLI alone is not enough.* Two annotators agreed with only $kappa = 0.31$, because spoken claims are fragmented and often true but absent from the key. Trained on written sentence pairs, it over-called contradictions, and its binary $kappa$ of 0.38 is too low to judge a speaker. A model learned from the labels fixed much of this, but it was built after seeing them and needs new participants to confirm it.

*Voice.* Every participant paused more and spoke more quietly on the hard program, and the model used this to order four of five participants correctly. But trained on the round, it learns what a hard round sounds like, not how confident a speaker sounds to a listener. This works against the Bullshit Score: giving hard rounds a low $C$ also lowers $B$ on the answers where bluffing is most likely. So $B$ rose only modestly, and only P03 stayed confident on code they could not support.

*Implications.* A claim checker is only as good as its answer key: annotators marked 77 of 247 claims (31%) as true but missing from it. An instructor would need to grow the key from real student answers, much as test cases grow from real bugs.

*Intended use.* The score should guide a tutor, not judge: a confident answer with unsupported claims gets a probing question, a hesitant one a hint. It should never be used to accuse or grade a speaker.

== Limitations
*Sample.* Five participants, 12 clips and three programs give low power. Held out by program, the forest fell to $kappa = 0.47$. We chose the NLI threshold on the claims we evaluated it on.

*Validity.* The ban on "I don't know" creates a laboratory bluff. Whisper mishears technical words, and hedged speech may lower both $C$ and the number of claims, so $B$ can understate a bluff.

*Annotators and recordings.* The annotators belong to the team and could open the recordings. Participants used their own microphones and rooms, so intensity is not comparable between them.

*Voice labels and self-ratings.* The voice model learned the round, not listener ratings, and for P02 and P03 its hard clip is a different program. Each self-rating is one item given after the answer, so it may reflect how the answer went.
