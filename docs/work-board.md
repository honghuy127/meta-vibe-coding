# Work board

What is being worked on now. Finished tasks, with their results and limits, are in the [archive](work-board-archive.md).

## Now

Levels 0 to 3 are accepted with known limits. [Level 4](meta-vibe-coding-proposal.md#level-4-look-after-the-tool-over-time), looking after a tool
over time, has started ([D036](decisions.md#d036-approve-the-scope-of-level-4)).

## Open tasks

| ID | Outcome | Status | Owner | Affected paths | Dependency / evidence / next action |
| --- | --- | --- | --- | --- | --- |
| T063 | Measure what a fresh agent does when an older tool has a problem | active | Claude Code, requested by repository owner | New plan and result under `artifacts/`, board, proposal | Step 1 of the [Level 4 plan](meta-vibe-coding-proposal.md#level-4-look-after-the-tool-over-time), at most 14 calls. The plan is frozen; it stays out of the repository until the calls are done, because an agent could read it there. SHA-256: `9897af2dd112444510043687c37c04eb62a009bce5cd2fa247d0a1d4441b7a1f`. |
| T064 | Make documents and guides easy to read and up to date | active | Claude Code, requested by repository owner | README, CONTRIBUTING, AGENTS.md, CLAUDE.md, `docs/`, `.github/` | Requested on 2026-12-23. Decisions, results and limits keep their meaning; links are checked. |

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
