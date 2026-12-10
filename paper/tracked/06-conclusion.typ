#import "../common.typ": todo, add, del

= Conclusion and Future Work
We proposed a late-fusion estimate of unsupported confidence in spoken code explanations. The language branch checks each spoken claim against a hand-written answer key with a pretrained NLI model, and the voice branch estimates how confident the speaker sounds. In a study with five participants and 247 human-tagged claims, NLI agreed weakly with the final labels ($kappa = 0.21$) and did not beat a TF-IDF baseline ($kappa = 0.29$) on three classes, although it did on the binary supported question (0.38 against 0.30). Human labels showed more unsupported claims on hard programs, but NLI did not reproduce this. A random forest trained post hoc on the NLI and TF-IDF scores raised agreement to $kappa = 0.59$ on held-out participants and recovered the human pattern. #del[#todo[Add the Bullshit Score result for RQ3 once the voice team's Confidence values are in.]]#add[The voice branch ranked the easy answer above the hard one for four of five participants but barely beat a constant baseline (MAE .46 against .50), and self-ratings confirmed that the hard programs felt harder. #todo[Add the Bullshit Score result for RQ3 once $U$ is final.]]

Future work should:
- record more participants, so that results can be tested for significance;
- #add[collect audio-only ratings by listeners, so that the voice model learns perceived confidence instead of the round;]
- grow the answer keys from the claims annotators marked as missing;
- fine-tune or prompt the claim checker on spoken explanations of code, where zero-shot NLI struggles with loose paraphrases;
- confirm the learned combination on new participants;
- weigh contradicted claims more than unsupported ones;
- test the score in a real setting, such as an oral exam, where the pressure to bluff is real.
