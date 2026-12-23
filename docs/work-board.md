# Work board

What is being worked on now. Finished tasks, with their results and limits, are in the [archive](work-board-archive.md).

## Now

Levels 0 to 4 are accepted with known limits ([D037](decisions.md#d037-accept-level-4-with-known-limits)). A plan for
[Level 5](meta-vibe-coding-proposal.md#level-5-hand-over-a-few-tasks), handing over a few tasks, has started ([D038](decisions.md#d038-approve-the-scope-of-level-5)). Two rehearsals found faults, and the words for it were changed after each. The check of the last change is not finished.

## Open tasks

| ID | Outcome | Status | Owner | Affected paths | Dependency / evidence / next action |
| --- | --- | --- | --- | --- | --- |
| T072 | Finish the check of the words for handing over a task | active | Claude Code; at most 3 agent calls, authorized by repository owner on 2026-12-23 | New record under `artifacts/`, the words on the page if needed | The check in T071 ended before the agent had tried its buttons. One fresh Claude agent, at most 3 calls, made-up data. Plan frozen before the first call, SHA-256 `beb4330aad229830b23080438330d50b1e8b82f3969b6e21eae72e8f1936705d`. Then the owner decides about [Level 5](meta-vibe-coding-proposal.md#level-5-hand-over-a-few-tasks). |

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
