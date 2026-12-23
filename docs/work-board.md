# Work board

What is being worked on now. Finished tasks, with their results and limits, are in the [archive](work-board-archive.md).

## Now

Levels 0 to 4 are accepted with known limits ([D037](decisions.md#d037-accept-level-4-with-known-limits)). A plan for
[Level 5](meta-vibe-coding-proposal.md#level-5-hand-over-a-few-tasks), handing over a few tasks, has started ([D038](decisions.md#d038-approve-the-scope-of-level-5)).

## Open tasks

| ID | Outcome | Status | Owner | Affected paths | Dependency / evidence / next action |
| --- | --- | --- | --- | --- | --- |
| T068 | Measure how agents take over a task that comes back, and what they do when nobody answers | active | Claude Code; at most 16 agent calls, authorized by repository owner on 2026-12-23 | New plan and result under `artifacts/`, proposal | Step 1 of the [Level 5 plan](meta-vibe-coding-proposal.md#level-5-hand-over-a-few-tasks): 4 conversations about handing over, 6 runs alone, 2 ratings. The plan is frozen and stays out of the repository until the calls are done. SHA-256: `e64bf9c0c5607e4f7732c041ce053b8c5e230b1a9ac6fe67b4453de45e0ddf1f`. |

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
