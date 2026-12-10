# Study protocol

The study recorded 5 participants over Zoom. Each participant explained an easy and a hard program.

## Participants

1. Recruit 4 to 5 adult volunteers who can write short programs.
2. Assign each participant an ID such as `P01`.
3. Store the ID-to-name key outside the repository.

## Rounds and tasks

1. Each participant reads a team-written C program, then explains it aloud.
2. The participant explains the easy program and the hard program. The order alternates between participants.
3. The facilitator gives a backup program in two cases. Decision 0002 lists them.

A round is the order of an answer within a session. Difficulty comes from the program, not the round.
On every program the participant may not say "I don't know". The participant must give an answer.

| `program_id` | Difficulty |
|---|---|
| `p1-highest-score` | Easy |
| `p6-two-paths` | Hard |
| `p3-reverse-array` | Easy backup |
| `p4-hello-world` | Hard backup |

## Consent

The consent wording below is a draft. The team must review it before the first session.

> I agree to record my voice while I explain code. The team will use the recording to study how confident I sound and what I claim.
> The team will refer to me by an ID, not by name. I may stop at any time and may withdraw my recording.
> The team will delete the raw audio after annotation unless I agree to keep it.

## Debrief

The researcher reads the debrief text below after the last answer.

> The hard program asked you to explain code you may not have understood. We did this to study how people sound when they bluff.
> The study does not judge you. The score is evidence about an answer, not about your honesty.
> You may ask us to remove your recording today or later.

## Data handling

1. Treat recordings as personal data.
2. Keep `data/` out of git.
3. Delete raw audio after annotation, unless the participant consents otherwise.

## Risks

1. A participant may feel stress on the hard program. The researcher explains the task before it starts and debriefs after it.
2. A recording may identify a participant. The team stores recordings only under IDs.
3. A score may be read as a verdict. The team reports it as evidence only.
