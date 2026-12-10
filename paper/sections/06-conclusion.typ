#import "../common.typ": todo

= Conclusion and Future Work
We proposed a late-fusion estimate of unsupported confidence in spoken code explanations. On 247 human-tagged claims, zero-shot NLI agreed weakly with the annotators ($kappa = 0.38$), while a random forest trained post hoc on its scores reached 0.59 on held-out participants. The voice branch ranked the easy answer above the hard one for four of five participants but barely beat a constant baseline (MAE .46 against .50). Because Confidence fell where claims were least supported, the Bullshit Score rose for only three of five participants; one stayed confident on code they could not support.

Future work should:
- record more participants, and confirm the learned combination and the voice model on them;
- collect audio-only ratings by listeners, so that the voice model learns perceived confidence instead of the round;
- grow the answer keys from the claims annotators marked as missing;
- test the score where the pressure to bluff is real, such as an oral exam.
