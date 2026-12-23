# Work board

What is being worked on now. Finished tasks, with their results and limits, are in the [archive](work-board-archive.md).

## Now

Levels 0 to 4 are accepted with known limits ([D037](decisions.md#d037-accept-level-4-with-known-limits)). A plan for
[Level 5](meta-vibe-coding-proposal.md#level-5-hand-over-a-few-tasks), handing over a few tasks, has started ([D038](decisions.md#d038-approve-the-scope-of-level-5)). The measurement is done and the page has words for it. No agent has tried these words yet.

## Open tasks

| ID | Outcome | Status | Owner | Affected paths | Dependency / evidence / next action |
| --- | --- | --- | --- | --- | --- |
| T070 | Rehearse handing over a task with the new words, several runs in a row and the end | active | Claude Code; at most 16 agent calls, authorized by repository owner on 2026-12-23 | New plan and result under `artifacts/`, the words on the page if needed | Step 3 of the [Level 5 plan](meta-vibe-coding-proposal.md#level-5-hand-over-a-few-tasks). The 16 calls are for two reviews of the words, four conversations of up to three messages and two ratings. The coordinator starts the runs of what was built by hand, on copies. The reviews are done and the words were changed after them. The plan is frozen and stays out of the repository until the calls are done. SHA-256: `d1039c2cfd1e2b1359ad54876115e65632cac3e8355a5e40fc7c22c707b8d03f`. |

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
