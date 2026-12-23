# Contributing

People and coding agents work here in the same way: same tasks, same documents, same review. Keep enough on record that somebody else can
continue without reading a private chat. Agents also follow [AGENTS.md](AGENTS.md).

## From task to merge

1. **Find or add a task** in the [work board](docs/work-board.md): the result you want, who does it, and which files it touches. If an agent does
   the work, name the person who asked for it.
2. **Read what binds you:** the [Level 0 scope](docs/level-0.md) for what the page must do, and the [decisions](docs/decisions.md) your task names.
3. **Make a short-lived branch**, such as `docs/level-0-examples` or `feat/retry-message`.
4. **Make one focused change.** Leave cleanup that has nothing to do with it for another task.
5. **Run the checks** below and read your own diff.
6. **Record the result** in the task's row: what was checked, what was not, and what comes next.
7. **Ask for a review** when the change affects behavior, scope, privacy or a claim about evidence. The task is done when that review is.

The board is the only place for the state of a task. Issues and pull requests can hold the discussion; link them from the row.

## Checks

Set up the project as the [README](README.md#try-it) describes. The page tests also need Node.js.

```sh
.venv/bin/python -m pytest -q
node --test tests/test_ui.cjs
git diff --check
```

For documents, also check that links and headings work and that the text agrees with the current scope. Small text changes need no new tests.
The programs in `scripts/` call live agents and can cost money, so they need the owner's yes.

## Working at the same time

- Use a separate worktree or clone for each parallel change. A branch alone does not keep files apart in a shared folder:

  ```sh
  git worktree add ../meta-vibe-coding-retry -b feat/retry-message main
  ```

- If you have to share a folder, write the files you need into your task row. Do not switch branches, stage, stash or clean up while somebody
  else is working there.
- Read shared files again before you change them.
- When you stop or hand over, write into the task: what is finished, what is open and what the next step is.

## Who decides what

The repository owner decides about scope, accepted risk, spending, live agent calls and everything that becomes public. Agents may do reviews
([D029](docs/decisions.md#d029-review-and-audit-with-ai-only)), but a review is not a decision. If only the author checked something, say so.

Record a choice in the [decision log](docs/decisions.md) when it changes scope, dependencies, data handling or how results are judged. Being
asked to build something does not include permission to push, merge, publish or spend.

## Code conventions

Python 3.12 and plain browser JavaScript, without a build step.

- **Names** say what something means in this project. Avoid abbreviations and flags whose meaning is unclear where they are used.
- **Structure:** small, focused functions. Add a layer or helper when something needs it today. Keep decisions testable without a model, storage or page.
- **Boundaries:** check user input and model output before you use them. Valid JSON is not yet a valid plan.
- **Unknown, missing, empty and false are different.** Keep them apart, and show both views of a plan from the same state.
- **Errors** are expected: limit time and retries, say what happened, and never put a prepared answer in place of a failed one.
- **Privacy:** no secrets in the repository, no private text in logs, made-up data in tests.
- **Dependencies** need a concrete reason and belong in `pyproject.toml` and `requirements.lock`.
- **Comments** explain why, or what would surprise the reader. They do not repeat the code.
- **Tests** check behavior and the failures that matter: unknown answers, changed answers, invalid plans, views that disagree. Do not compare exact
  model wording.

Follow the style of the file you are in.

## Filenames and directories

- New documents and folders: lower case with hyphens, such as `writing-guide.md`. Standard names such as `README.md` stay as they are.
- Name a file after its subject, not its author, tool or version. Start with a date (`YYYY-MM-DD-`) only for a record of something that happened.
- Documents go to `docs/`, records of tests to `artifacts/`, evaluation tools that are used again to `scripts/`. A script for one test stays beside its record.
- Extend a document that fits before you add one. Do not create empty folders or one folder for each person or agent.
- When you move or rename something, correct the links in the same change.

## Where information belongs

Each fact has one home. Other documents link to it.

| Information | Home |
| --- | --- |
| What exists, first start | [README](README.md) |
| Settings, limits, storage | [Running with an agent](docs/running-with-agents.md) |
| Direction, and the plan for each level | [Proposal](docs/meta-vibe-coding-proposal.md) |
| What the page must do | [Level 0 scope](docs/level-0.md) |
| State of tasks | [Work board](docs/work-board.md), finished notes in its [archive](docs/work-board-archive.md) |
| Decisions and their reasons | [Decision log](docs/decisions.md) |
| How to write | [Writing guide](docs/writing-guide.md) |
| Instructions for agents | [AGENTS.md](AGENTS.md) |
