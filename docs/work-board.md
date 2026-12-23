# Work board

What is being worked on now. Finished tasks, with their results and limits, are in the [archive](work-board-archive.md).

## Now

Levels 0 to 3 are accepted with known limits. [Level 4](meta-vibe-coding-proposal.md#level-4-look-after-the-tool-over-time), looking after a tool
over time, has started ([D036](decisions.md#d036-approve-the-scope-of-level-4)).

## Open tasks

| ID | Outcome | Status | Owner | Affected paths | Dependency / evidence / next action |
| --- | --- | --- | --- | --- | --- |
| T066 | Review the words for looking after a tool and rehearse them | active | Claude Code; at most 20 agent calls, authorized by repository owner on 2026-12-23 | New plan and result under `artifacts/`, page words | Step 3 of the [Level 4 plan](meta-vibe-coding-proposal.md#level-4-look-after-the-tool-over-time). Two reviews are done and led to clearer words. Then a problem, a change that is taken back and a move to an empty folder for each of the two tools. The plan is frozen and stays out of the repository until the calls are done. SHA-256: `835d560ab3ff571276bbe3b9f3f9e25917ece1cbb813a55a00f9a0a03f1ef97b`. |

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
