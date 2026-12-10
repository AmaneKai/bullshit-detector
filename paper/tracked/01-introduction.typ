#import "../common.typ": todo, add, del

= Introduction
Explaining code aloud is a common way to check understanding, in code reviews, oral exams, thesis defenses and job interviews. A speaker can sound sure while the claims they make are not backed by the code. Frankfurt describes bullshit as speech produced without regard for the truth, which is hard to avoid when a person must keep talking without knowing @frankfurt2005. Pennycook et al. study how people receive such statements but build no detector @pennycook2015.

We define bullshit here as _unsupported confidence_: the speaker sounds confident and the claims lack support in a reference. Each part alone is common and harmless. A confident speaker with correct claims is simply competent, and a hesitant speaker with wrong claims is visibly unsure. The case worth flagging is the combination, because listeners tend to trust a confident delivery. Our system therefore measures the two parts separately and combines them only at the end. It does not read intent. A high score is evidence of a possible bluff and nothing more.

Existing work detects deception from voice or text @levitan2018 @mansbach2021, or predicts how confident a speaker sounds @miranda2025. To our knowledge, no work checks the _content_ of a spoken code explanation against a reference and combines that check with vocal confidence.

We ask three research questions:

+ *RQ1.* How well does a pretrained NLI model agree with human annotators when it labels spoken claims about code as supported, unsupported or contradicted by an answer key#del[?]#add[, and does it agree better than a simple word-overlap (TF-IDF) baseline?]
+ *RQ2.* #del[Does the NLI model agree with the annotators better than a simple word-overlap (TF-IDF) baseline?]#add[Can a voice-only model, trained on other participants, tell a participant's easy answer from their hard one?]
+ *RQ3.* Is the Bullshit Score higher when participants explain a hard program than when they explain an easy one?

For #del[RQ2]#add[RQ1] we expect NLI to beat TF-IDF, because word overlap cannot tell "it sorts the array" from "it does not sort the array". #add[For RQ2 we expect more and longer pauses on hard programs, because participants need time to work out code they do not understand. ]For RQ3 we expect a higher Unsupported Level on hard programs, since participants were not allowed to admit that they did not know.

Our contributions are:
- a two-branch, late-fusion design that separates _how_ something is said from _what_ is said;
- a claim-checking pipeline that turns a spoken explanation into claims and checks each one against a hand-written answer key;
- a small recorded study with 5 participants, 12 answers and 247 claims, each claim tagged by two annotators with a third as tie-breaker;
- an evaluation of NLI against human tags and a TF-IDF baseline, including where NLI fails on disfluent speech#del[.]#add[;]
- #add[a voice-only Confidence model tested on unseen participants and compared with their self-ratings.]
