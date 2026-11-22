# 0002: Round meaning

Status: proposed. Team V and Team L must both agree.

## Context

The first two sessions did not follow the protocol in `docs/design/study-protocol.md`.
Every participant explained programs written by the team, not their own code.
The programs were one easy program and one hard program, and the order differed by participant.
Participant P02 explained the hard program first, then the easy one, then a bonus program.
The `clips` table allowed only round 1 and round 2.

## Decision

A round is the order of an answer within a session, starting at 1.
The `program_id` column holds the program. The `clips` table accepts any round from 1.
Round no longer means "own code" or "unfamiliar code".

## Consequences

1. Team V decides whether the per-speaker baseline uses round 1. Round 1 is now easy for some participants and hard for others.
2. Team L reads the program from `program_id`, never from `round`.
3. Evaluation compares easy and hard programs through `program_id`, not through `round`.
4. A study-protocol update must follow. The protocol text still describes the old design.
