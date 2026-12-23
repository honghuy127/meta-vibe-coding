# Meta Vibe Coding

Coding agents build what you ask for. This project helps people who are not programmers work out **what to ask for**, and
then how to check the result, bring it to its users and keep it working.

You describe an idea in your own words. The page asks one question at a time, tells you what the answer means for you, and
saves a plan that a coding agent can build from. Sometimes the best answer is a tool that already exists, or building nothing.

```mermaid
flowchart LR
    owner([You]) <--> page[This page]
    page <--> agent[Your coding agent<br/>OpenCode, Claude Code or Codex]
    page --> brief[/Saved plan/]
    brief --> build[An agent builds]
    build --> check[A second agent checks]
    check --> use[The tool reaches its users]
    use --> care[It is looked after]
```

The page does the first part itself. For everything after the saved plan it gives you words to copy into your coding agent: building, checking,
delivery, repairs and changes, and handing over a task that comes back. It never builds, publishes or buys anything, and it runs no AI model of
its own.

## What works today

This is a prototype. The project grows in levels, and the repository owner accepts each one.

| Level | What it adds | Status |
| --- | --- | --- |
| 0 | From an idea to a clear plan | Accepted ([D031](docs/decisions.md#d031-accept-level-0-with-known-limits-and-start-level-1)) |
| 1 | A plan that a coding agent can build from | Accepted ([D033](docs/decisions.md#d033-accept-level-1-with-known-limits)) |
| 2 | Checking and correcting what was built | Accepted ([D034](docs/decisions.md#d034-accept-level-2-with-known-limits)) |
| 3 | Bringing the tool to its users | Accepted ([D035](docs/decisions.md#d035-accept-level-3-with-known-limits)) |
| 4 | Looking after the tool over time | Accepted ([D037](docs/decisions.md#d037-accept-level-4-with-known-limits)) |
| 5 | Handing over a few tasks that come back | Accepted ([D039](docs/decisions.md#d039-accept-level-5-with-known-limits)) |

**Know the limits.** Almost all evidence comes from AI agents playing the owner and reviewing the results. No study with real
people has been done, so nobody knows yet how well non-programmers manage alone. Do not use it for tools that hold other people's
personal data. Each decision above lists what was not tested.

## Try it

You need macOS or Linux, Python 3.12, and one coding agent that is installed and signed in:
[OpenCode](https://opencode.ai/v2/docs/cli/), [Claude Code](https://code.claude.com/docs/en/cli-reference) or
[Codex](https://learn.chatgpt.com/docs/non-interactive-mode).

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m pip install --no-deps --no-build-isolation -e .
.venv/bin/python -m uvicorn meta_vibe_coding.app:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open <http://127.0.0.1:8000>. The page shows whether an agent is connected. For now none is, so nothing is sent.

To let it ask your agent, stop the server and start it again with the agent's name (`claude`, `codex` or `opencode`):

```sh
MVC_AGENT=claude MVC_ENABLE_AGENT=1 .venv/bin/python -m uvicorn meta_vibe_coding.app:app --host 127.0.0.1 --port 8000 --no-access-log
```

> [!IMPORTANT]
> From then on, what you type goes to that agent and its model provider, which may keep it and may charge for it.
> Use made-up ideas while you try the prototype.

[Running with an agent](docs/running-with-agents.md) explains the settings, limits, costs and what is stored.

## Find your way

| If you want to | Read |
| --- | --- |
| Set up an agent, or understand limits, privacy and errors | [Running with an agent](docs/running-with-agents.md) |
| Change something, as a person | [Contributing](CONTRIBUTING.md) |
| Change something, as a coding agent | [AGENTS.md](AGENTS.md) |
| Know where the project is going and why | [Proposal](docs/meta-vibe-coding-proposal.md) |
| Know exactly what the page must do | [Level 0 scope](docs/level-0.md) |
| See what is being worked on | [Work board](docs/work-board.md) |
| Look up why something was decided | [Decisions](docs/decisions.md) |
| See how something was tested | [Archive of finished work](docs/work-board-archive.md) and `artifacts/` |

The project has no license yet, so reuse needs the owner's permission.
