# 0002: Round meaning

Status: accepted by Team L. Team V has not yet agreed.

## Context

Writing code and explaining code are different skills. The team dropped the own-code round.
Every participant now explains code that the team wrote.
Each participant gets one easy program and one hard program.
The team uses a backup program only in two cases.
A participant who looks lost on the easy program gets the easy backup.
A participant who looks knowledgeable on the hard program gets the hard backup.
The team counterbalances the order. Some participants go from easy to hard and others from hard to easy.
Participant P03 explained the hard program first, then the easy one, then the hard backup.
The old design called round 1 the own-code baseline. That round no longer exists.
The `clips` table allowed only round 1 and round 2.

## Decision

A round is the order of an answer within a session, starting at 1.
The `program_id` column holds the program. The `clips` table accepts any round from 1.
Round no longer means "own code" or "unfamiliar code".
Difficulty comes from the program, not from the round.

## Consequences

1. Team V decides the baseline for per-speaker normalization. Round 1 is easy for some participants and hard for others. The easy program is a more consistent baseline.
2. Team L reads the program from `program_id`, never from `round`.
3. Evaluation compares easy and hard programs through `program_id`, not through `round`.
4. The team chose backup programs by how the participant performed. A backup clip is therefore not comparable with a main clip. Analysis reports backup clips separately.
5. A study-protocol update must follow. The protocol text still describes the old design.
