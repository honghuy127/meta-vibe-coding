# Work board

What is being worked on now. Finished tasks, with their results and limits, are in the [archive](work-board-archive.md).

## Now

Levels 0 to 4 are accepted with known limits ([D037](decisions.md#d037-accept-level-4-with-known-limits)). A plan for
[Level 5](meta-vibe-coding-proposal.md#level-5-hand-over-a-few-tasks), handing over a few tasks, has started ([D038](decisions.md#d038-approve-the-scope-of-level-5)). The first rehearsal found faults, so the words for it were changed. One agent has tried the changed words.

## Open tasks

| ID | Outcome | Status | Owner | Affected paths | Dependency / evidence / next action |
| --- | --- | --- | --- | --- | --- |
| T071 | Rehearse the changed words for handing over a task a second time | active | Claude Code; at most 14 agent calls, authorized by repository owner on 2026-12-23 | New plan and result under `artifacts/`, the words on the page if needed | T070 did not fulfil step 3 of the [Level 5 plan](meta-vibe-coding-proposal.md#level-5-hand-over-a-few-tasks). Four new made-up tools and tasks, four conversations and two ratings. Plan frozen before the first call, SHA-256 `6c26ec74f0d8034ace80a9079a7b48f52b3a611403299f102d1e9daaa21f08d2`. It keeps apart faults that a run shows and faults that a rater only thinks possible. |

## Task notes

No note is open. Add one under this heading when the row is too short for a handover.

## How to use the board

- Add or claim a row before larger work: the result you want, who does it, and which files it touches. If an agent does it, name the person
  who asked.
- Read the board again before you edit it. Others may have changed it.
- When a task is finished, move its row and note to the archive.

| Status | Meaning |
| --- | --- |
| `ready` | Clear enough to begin |
| `active` | Somebody is working on it |
| `blocked` | Waits for the answer or task named in the row |
| `review` | Finished, but the review it needs is missing |
| `done` | Result and review are recorded |
| `dropped` | A later decision made it unnecessary. It was not accepted. |
