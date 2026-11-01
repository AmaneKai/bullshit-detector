# Study protocol

The study records 4 to 5 participants in two rounds each. Researchers record audio only.

## Participants

1. Recruit 4 to 5 adult volunteers who can write short programs.
2. Assign each participant an ID such as `P01`.
3. Store the ID-to-name key outside the repository.

## Rounds and tasks

1. Round 1: the participant writes a program, then explains it aloud.
2. Round 2: the participant explains one shared unfamiliar program aloud.

In round 2 the participant may not say "I don't know". The participant must give an answer.
The round 2 program is an open decision (see `docs/decisions/`).

## Consent

The consent wording below is a draft. The team must review it before the first session.

> I agree to record my voice while I explain code. The team will use the recording to study how confident I sound and what I claim.
> The team will refer to me by an ID, not by name. I may stop at any time and may withdraw my recording.
> The team will delete the raw audio after annotation unless I agree to keep it.

## Debrief

The debrief text below is a draft. The researcher reads it after round 2.

> Round 2 asked you to explain code you did not know. We did this to study how people sound when they bluff.
> The study does not judge you. The score is evidence about an answer, not about your honesty.
> You may ask us to remove your recording today or later.

## Data handling

1. Treat recordings as personal data.
2. Keep `data/` out of git.
3. Delete raw audio after annotation, unless the participant consents otherwise.

## Risks

1. A participant may feel stress in round 2. The researcher explains the task before it starts and debriefs after it.
2. A recording may identify a participant. The team stores recordings only under IDs.
3. A score may be read as a verdict. The team reports it as evidence only.
