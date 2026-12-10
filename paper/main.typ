#import "@preview/charged-ieee:0.1.4": ieee
#import "common.typ": todo

#show: ieee.with(
  title: [Detecting Unsupported Confidence in Spoken Code Presentations: A Late-Fusion Voice and Language Approach],
  abstract: [
    Students sometimes explain code aloud with more confidence than their understanding supports. We call this _unsupported confidence_ and propose a system that scores it from speech. A voice branch estimates how confident the speaker sounds from acoustic and Wav2Vec2 emotion features. A language branch transcribes the speech with Whisper, splits it into claims, and checks each claim against a hand-written answer key with a pretrained natural language inference (NLI) model. The share of claims the key does not support is the Unsupported Level. Late fusion multiplies the two into a Bullshit Score, which is evidence of a possible bluff and not proof of intent. Five participants explained team-written C programs of easy and hard difficulty over Zoom, which gave 12 answers and 247 claims. Two annotators tagged every claim, and a third settled disagreements. We compare the NLI labels with these human tags and with a TF-IDF baseline. The annotators agreed only fairly ($kappa = 0.31$). NLI reached $kappa = 0.21$ against the final labels and TF-IDF 0.29, while NLI was better at separating supported from unsupported claims (0.38 against 0.30). By the human labels, the mean Unsupported Level rose from .22 on the easy program to .55 on the hard one, a rise that NLI did not reproduce. A random forest trained post hoc on the NLI and TF-IDF scores reached $kappa = 0.59$ on held-out participants and recovered this rise. A voice-only ridge regression ranked the easy answer above the hard one for four of five unseen participants, but beat a constant baseline only slightly (mean absolute error .46 against .50). Self-ratings confirmed that the hard programs felt harder. Because Confidence fell where the Unsupported Level rose, the Bullshit Score rose on the hard program for only three of five participants.
  ],
  authors: (
    (
      name: "Nash Radley Agraviador",
      organization: [De La Salle University],
      location: [Manila, Philippines],
      email: "nash_agraviador@dlsu.edu.ph"
    ),
    (
      name: "Avram Nathaniel Tiu",
      organization: [De La Salle University],
      location: [Manila, Philippines],
      email: "avram_nathaniel_tiu@dlsu.edu.ph"
    ),
    (
      name: "Ramil Carlos Ranara",
      organization: [De La Salle University],
      location: [Manila, Philippines],
      email: "ramil_ranara@dlsu.edu.ph"
    ),
    (
      name: "Evan Riley Calupig",
      organization: [De La Salle University],
      location: [Manila, Philippines],
      email: "evan_calupig@dlsu.edu.ph"
    ),
    (
      name: "Jan Aviel Tacubao",
      organization: [De La Salle University],
      location: [Manila, Philippines],
      email: "jan_tacubao@dlsu.edu.ph"
    ),
  ),
  index-terms: ("Confidence estimation", "Natural language inference", "Late fusion", "Speech emotion", "Programming education", "Bluff detection"),
  bibliography: none,
  figure-supplement: [Fig.],
)

#include "sections/01-introduction.typ"
#include "sections/02-related-work.typ"
#include "sections/03-methodology.typ"
#include "sections/04-results.typ"
#include "sections/05-discussion.typ"
#include "sections/06-conclusion.typ"

#bibliography("refs.bib", style: "apa")

#include "sections/07-ai-use-declaration.typ"

