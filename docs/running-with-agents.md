# Running with an agent

This guide is for the person who starts the app. It covers the settings, what the limits do, what is stored where, and what the app
cannot protect you from. The [README](../README.md#try-it) has the first start.

## Choose an agent

One server uses one agent. If it fails, the app says so; it never switches to another agent or model.

| Agent | How it is restricted | Good to know |
| --- | --- | --- |
| Claude Code | Restricted safe mode: no tools, no MCP servers, no slash commands, no saved session | Uses your normal sign-in. One request can hide several attempts, because the app raises `MAX_STRUCTURED_OUTPUT_RETRIES` to 10 ([D016](decisions.md#d016-give-claude-more-structured-output-attempts-and-match-quotes-by-words)). |
| Codex | Read-only sandbox, never asks to leave it, no web search, no saved session | Uses your normal sign-in but ignores your Codex configuration, so custom provider profiles do not work. |
| OpenCode | Own process, one planning agent for which every tool is denied | Keeps your provider settings. The way to use a local model: set it up in OpenCode, not here. |

Sign in with the agent's own tools. The app has no fields for keys and calls no model provider itself.

These restrictions limit what the model can do. They are not a wall around the program: the installed agent, its plugins and settings
managed by your organization still run with your rights. OpenCode can load plugins and keep sessions; managed Claude hooks can still run.

## Settings

Set these as environment variables before the server starts.

| Variable | Meaning | Default |
| --- | --- | --- |
| `MVC_ENABLE_AGENT` | `1` lets the app call the agent. Anything else keeps it off. | off |
| `MVC_AGENT` | `opencode`, `claude` or `codex` | `opencode` |
| `MVC_AGENT_MODEL` | Model name passed to the agent | the agent's own choice |
| `MVC_AGENT_MAX_CALLS` | Agent calls until the server is restarted, 1 to 7 | 7 |
| `MVC_REQUEST_TIMEOUT_SECONDS` | Longest time for one request, with the start of the agent | 300 |
| `MVC_SESSION_TIMEOUT_SECONDS` | Longest time for one idea; at least the request time | 1800 |
| `MVC_AGENT_ENV` | Names, separated by commas, of extra environment variables the agent needs | none |

Codex with a fixed model, for example:

```sh
MVC_AGENT=codex MVC_AGENT_MODEL=gpt-6-luna MVC_ENABLE_AGENT=1 .venv/bin/python -m uvicorn meta_vibe_coding.app:app --host 127.0.0.1 --port 8000 --no-access-log
```

## Limits and costs

- An idea can have five questions, seven agent calls and thirty minutes. The server allows seven calls in total until you restart it.
- Only a request that really started the agent counts. The last call asks for a result instead of another question.
- The app does not retry by itself. At the time limit it stops the agent, or tells you that one may still be running.
- **None of this is a spending limit.** Set that with your agent or provider. If the agent does not report usage or cost, the
  page leaves it unknown.

## What is stored

| Where | What |
| --- | --- |
| Your browser | The current idea, so a reload keeps it. "New idea" deletes it. Only one idea is kept, also with several tabs. |
| This server | Nothing. Every request sends the whole conversation again. |
| The saved plan | All your messages, also those the plan could not use (`not_assessed`). Read it before you share it. |
| The agent and its provider | Whatever they keep. The app cannot see or change that. |

After an update of the app, reload the page. If the update changed what is saved, the page shows your earlier words so that you can copy
them, but it cannot continue that idea.

## What the app checks

Every reply must fit one fixed JSON format; anything else is refused. The page keeps your words after an error, marks older results as
outdated and says what you can do next.

A statement counts as confirmed only with a quote from one of your messages. The app checks that those words exist. **It cannot tell
whether they support the statement, or whether you changed your mind later.** That is why the page shows your words beside each
statement. [Level 0](level-0.md#conversation-and-brief-contract) has the exact rules.

## OpenCode without payment

Free models change often, and OpenCode can use other models for small jobs such as titles.

1. List the models with `opencode --standalone models` and check the [current prices](https://opencode.ai/v2/docs/console/models/).
2. Set the exact free model in `MVC_AGENT_MODEL`.
3. Set the same model for OpenCode's own `title`, `summary` and `compaction` agents.

A message about a free limit concerns that request and route, not always your whole account.

<details>
<summary>The recorded free pilot</summary>

The pilot runner belongs to a test from October 2026. Its call allowance is used up, so it only reports that:

```sh
.venv/bin/python -m meta_vibe_coding.pilot
```

A new pilot needs a new record with an agreed allowance. `--serve --free-pricing-checked` then starts one continuation. It reserves the
calls with a claim file in `artifacts/`, which blocks a second start until the attempts are entered in the record. Requests and results go to
a private file under `/tmp`; read it before you share it. `--recheck-after-login` allows a start before the recorded waiting time is over.

For an OpenCode Console workspace, `--export-native-routing FILE` writes its routing to a private file without credentials. Pass that file
as `OPENCODE_CONFIG`, and make a new one when the workspace changes. Do not copy values from `opencode debug config`, which hides some.

</details>

## Versions that were tried

OpenCode 2.0.12, 2.2.0 and 2.2.1; Claude Code 2.1.312, 2.1.316, 2.1.317, 2.1.355 and 2.1.357; Codex 0.165.0, 0.166.0 and 0.180.0. For some of
them, among them the newest Claude Code and Codex, only the options were compared, without a live call from the app. The app checks the options of the installed version before the first call and stops if one is
missing.

An update of an agent can change how it behaves. On 2026-12-23 a new Codex version
[approved its own requests](work-board-archive.md#t061-rehearse-the-delivery) to leave the sandbox in a test, because the test had not set
that policy. The app does set it.

References: [OpenCode permissions](https://opencode.ai/v2/docs/permissions/),
[Claude Code options](https://code.claude.com/docs/en/cli-reference),
[Codex without a screen](https://learn.chatgpt.com/docs/non-interactive-mode).
