# Meta Vibe Coding

Meta Vibe Coding wraps a coding agent to help non-experts decide what software
they need, understand the consequences, and prepare a useful handoff. It can
recommend an existing tool or advise against building. The goal is a working
solution for general vibe coding, not a paper or a Kanji-specific product.

**Architecture:** owner → this page and its limits → OpenCode, Claude Code or Codex → the
agent's model provider. This repository does not run inference, manage model servers, or call
model APIs directly. A local model is an option only through a configured coding agent, such as
OpenCode.

**Current state:** a Level 0 web prototype. The owner describes an idea, answers one question at a
time, corrects anything, and saves a JSON brief for a developer. The page also gives the words for handing that brief to a coding agent, for having another agent check what was built, and for bringing it to the people who will use it. Agent execution is disabled by
default. The repository owner accepted Level 0 on 2026-12-23 with known limits
([D031](docs/decisions.md#d031-accept-level-0-with-known-limits-and-start-level-1)): no real person has tested
it, the AI reviewers [disagree](docs/work-board-archive.md#t046-c05-again-and-full-owner-sessions) on whether simulated
owners understood enough, and only their author has checked the last code fixes. All acceptance cases with a
simulated operator pass with both AI reviewers. Level 1, a brief that a coding agent can build from, was accepted on the same day
([D033](docs/decisions.md#d033-accept-level-1-with-known-limits)). Level 2, checking and correcting what an agent built,
was accepted on that day too, also with known limits ([D034](docs/decisions.md#d034-accept-level-2-with-known-limits)). Level 3,
putting a tool where it is used, followed on the same day ([D035](docs/decisions.md#d035-accept-level-3-with-known-limits)). Its words were rehearsed with two
tools on one Mac, and one small game without personal data was on a real host for a short time.

Until 2026-12-22 the product was a structured wrapper that kept facts in its own state. It was
removed because [plan 8](docs/work-board-archive.md#t039-ai-review-of-2026-12-22) and the
[handoff test](docs/work-board-archive.md#t040-handoff-test) showed no benefit for its extra cost
([D030](docs/decisions.md#d030-make-the-chat-the-level-0-product)). Its code is in Git history
(last commit `91f9d72`), and its evidence stays in `artifacts/` and the
[work board](docs/work-board.md).

## Run the prototype

Use Python 3.12 and install/configure at least one supported coding agent through
its own tooling. The lockfile captures the checked Python dependencies on macOS.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m pip install --no-deps --no-build-isolation -e .
.venv/bin/python -m uvicorn meta_vibe_coding.app:app --host 127.0.0.1 --port 8000 --no-access-log
```

Open <http://127.0.0.1:8000>. Without enabling an agent, the page shows setup status
and sends no ideas. Once its account, data destination, permissions, and spending
controls are agreed, restart with `MVC_AGENT=opencode`, `claude`, or `codex` and
`MVC_ENABLE_AGENT=1`. These settings select one agent; there is no fallback.
Configure authentication through that agent, not application-specific API keys.

The live Codex development checks used `gpt-6-luna` with the existing native ChatGPT
login. To select that agent/model explicitly:

```sh
MVC_AGENT=codex MVC_AGENT_MODEL=gpt-6-luna MVC_ENABLE_AGENT=1 .venv/bin/python -m uvicorn meta_vibe_coding.app:app --host 127.0.0.1 --port 8000 --no-access-log
```

Account access and usage limits still apply; this is not a free-usage guarantee.
After an update, reload the page and start a new idea. Ideas saved in the browser by versions
before `chat-brief-2` are deleted when the page loads.

For an OpenCode free plan, select an exact currently free model from
`opencode --standalone models` and pin `MVC_AGENT_MODEL`. OpenCode can choose
helper models separately: pin its native `title`, `summary`, and `compaction`
agents too. The dated pilot artifact records the process-local configuration used;
it leaves global settings unchanged. Free availability and quotas can change.
The app reports native errors without retrying or selecting a paid route.
A free-limit response applies to that request and routing context; it does not
establish that every session on the account is blocked.

The pilot runner checks the recorded cooldown without starting an agent:

```sh
.venv/bin/python -m meta_vibe_coding.pilot
```

Before a live continuation, review native settings and [current free pricing](https://opencode.ai/v2/docs/console/models/).
Only then use the explicit confirmation flag to start the fictional pilot:

```sh
.venv/bin/python -m meta_vibe_coding.pilot --serve --free-pricing-checked
```

This reserves the remaining recorded invocations for one continuation. An ignored
claim file blocks later or concurrent launches until the attempts and any new
cooldown are reconciled in the pilot record. Claims remain after startup failures;
review the evidence before authorizing another run. A private JSONL file under
`/tmp` records source hashes and HTTP inputs and results, including failures.
It contains fictional owner text; inspect it before sharing. Raw CLI events and
browser observations are not captured. Model pins do not enforce a dollar cap.
After changing the native login, `--recheck-after-login` permits an explicit retry
before the old cooldown, with the same pricing check, allowance and claim rules.
It records the reason for retrying; it does not establish renewed quota.

For a native Console workspace, export its resolved routing to a private file:

```sh
.venv/bin/python -m meta_vibe_coding.pilot --export-native-routing /tmp/mvc-native-routing.json
```

Reference it with `OPENCODE_CONFIG=/tmp/mvc-native-routing.json` when starting the
pilot. The exporter makes no inference request and copies no credentials or model
catalog. It rejects redacted values and never overwrites an existing file. Do not
replay values from `opencode debug config`: its header values are redacted.
Keep this native routing file private and regenerate it after workspace changes.

| Variable | Meaning |
| --- | --- |
| `MVC_AGENT` | `opencode` (default), `claude`, or `codex`. |
| `MVC_ENABLE_AGENT` | Set to `1` only when agent execution is authorized. |
| `MVC_AGENT_MODEL` | Optional native model selector forwarded to the agent's `--model` flag. No model download or provider call is made by this app. |
| `MVC_AGENT_ENV` | Optional comma-separated names of extra native configuration/auth environment variables to forward. Values are never written to the repo. |
| `MVC_AGENT_MAX_CALLS` | Agent calls this server allows in total until restart, 1–7; default 7. A new idea does not reset it. Separate from the seven assessments each idea may use. |
| `MVC_REQUEST_TIMEOUT_SECONDS` | Request deadline including CLI startup; default 300. |
| `MVC_SESSION_TIMEOUT_SECONDS` | Whole interaction limit; default 1,800, at least the request deadline. |

The app forwards normal authentication/config references for the selected agent.
For extra providers or organization-specific settings, explicitly forward the
required native environment names. Removed `MVC_BACKEND` settings fail startup
instead of silently selecting another route. Old `MVC_API_*` and local-model
settings have no supported execution path.

## Agent boundaries

Each request uses a fresh temporary working directory, passes the conversation through stdin,
bounds output, and validates the final JSON against one closed schema. The agent receives the
whole conversation and the remaining limits every time; nothing is stored on the server. The
planning policy goes through each agent's native system/developer instruction surface, and owner
text stays in the data input. Prompt, schema and conversation may use 64,000 bytes; more stops
before the CLI starts and uses no assessment.

The brief lists what the owner told the agent as `confirmed` statements, each with the owner's
words. The app checks that every quote appears in one owner message as whole words, ignoring case
and spacing. A statement without such a quote moves to the assumptions and says so. A message that
only says “I do not know” confirms nothing. The latest question stays among the open questions
until the owner sends something else, and a result is not `ready` while that question is
unanswered or nothing is confirmed. Other words may or may not answer it; the agent judges that. **The check proves that the words
exist. It cannot tell whether they support the statement or whether a later message replaced
them**, which is why the page shows the words beside each statement.

At the deadline the app stops the agent and every process of its group, or says that one may still be
running. It never resumes another session, retries by
itself, or switches agents. Five questions and seven assessments are allowed per idea; only a
request that started an agent process counts. The last available call asks for a provisional result,
because a question could no longer be answered ([D023](docs/decisions.md#d023-keep-the-session-in-the-browser-and-count-only-started-calls)).
Retry is offered only while an allowance is left. Internal model calls and retries are separate
and may not be reported; unknown token usage or cost stays unknown.

| Agent | Planning boundary and configuration |
| --- | --- |
| OpenCode | Private `--standalone` process, JSON events, custom planning agent with v2 deny-all permission rules. Native inline/provider settings are preserved beneath the planning policy. Local inference is configured in OpenCode, outside this repo. |
| Claude Code | Safe/restricted mode, no built-in tools or MCP servers, no slash commands, and no saved session. Safe mode preserves native authentication rather than requiring API credentials of its own. |
| Codex | Read-only sandbox, command/browser/extension features disabled, no saved session, user config/rules ignored. Saved authentication is reused; model selection uses the native default or explicit `MVC_AGENT_MODEL`. Custom provider profiles are not currently preserved in this restricted mode. |

These flags constrain model actions; they are not an OS isolation guarantee.
Installed agent code and operator-managed configuration remain trusted. OpenCode
can load native plugins/MCP during startup and persist sessions; managed policy can
override permissions. Claude managed hooks may still run. Review these native
settings before live or private-data use. This app's browser state does not control
agent/provider retention. Invocation counts and time limits are not dollar caps;
use the selected agent/provider's spending controls before enabling calls.

CLI contracts checked: OpenCode 2.0.12, 2.2.0 and 2.2.1, Claude Code 2.1.312,
2.1.316, 2.1.317 and 2.1.355, Codex CLI 0.165.0 and 0.166.0.
Help/version inspection and mocked events do not establish live compatibility.
Codex development checks do not establish product acceptance. Its exact
disabled Code Mode host startup notice is accepted; other errors and tool activity
still fail.
References: [OpenCode CLI](https://opencode.ai/v2/docs/cli/),
[permissions](https://opencode.ai/v2/docs/permissions/),
[Claude CLI](https://code.claude.com/docs/en/cli-reference),
[Codex non-interactive mode](https://learn.chatgpt.com/docs/non-interactive-mode).

Codex receives a private, request-owned `response-schema.json` through its native
`--output-schema` option, with identical schema content in stdin. This file is
input from this app, not agent-created output. Claude Code receives the same schema text
through native `--json-schema`. OpenCode receives the schema in stdin only. All three
use the same strict local validation; native constrained decoding is not claimed
for OpenCode. JSON inside a code fence stays rejected. Claude calls set
Claude Code's undocumented `MAX_STRUCTURED_OUTPUT_RETRIES` to 10, overriding any
value you set, so one request can make several hidden attempts. Sonnet's fit the
default 300-second limit; a slower model may need a longer `MVC_REQUEST_TIMEOUT_SECONDS`
([D016](docs/decisions.md#d016-give-claude-more-structured-output-attempts-and-match-quotes-by-words)).

## Check and review

```sh
.venv/bin/python -m pytest -q
node --test tests/test_ui.cjs
.venv/bin/python -m pip check
```

Checks use agent/process doubles and small local subprocesses, without inference.
Subprocess checks need permission to launch and terminate their process groups.
They cover the reply schema, quote checking, revised answers, recovery, limits and stale
responses. They cannot judge recommendation quality or owner understanding.

Three scripts under `scripts/` use live agents and are evaluation tools, not product.
`acceptance_cases.py` runs one [acceptance case](artifacts/l0-acceptance-cases-v11.json) through the real page controller.
`simulate_sessions.py` lets simulated non-experts use the real page controller on the idea cards of
the [session template](artifacts/l1-session-template-v7.json). `handoff_test.py` checks whether a coding agent can start from a saved brief (T048).
The scripts of the later comparison (T050) are in Git history at `4043bca`.
Run them only when those calls are authorized. The
wrapper-against-chat harness was removed with the wrapper. What each past run showed, with its
limits, is in the [work board](docs/work-board.md) and its [archive](docs/work-board-archive.md).

Earlier direct-model experiments are retained under `artifacts/legacy/`; they are
historical evidence, not acceptance of the current product. Their Git
SHAs identify the design baseline; the prior uncommitted implementation snapshots
are not retained, so those attempts cannot be replayed exactly from this checkout.

The current idea is saved in this browser's local storage, so a reload restores
it; starting a new idea deletes it. One idea is saved at a time: if another tab starts a new one, or the
browser refuses to save, the page says at once that a reload would lose the idea. Nothing is stored on the server. A page that was open while the app was updated must be reloaded. If the update changed what is saved,
the page shows what you wrote before, to copy, but cannot continue that idea. A failure says
whether the agent has stopped, what to do next, and shows the input that is kept. Failed requests retain replies, mark older results outdated, and disable stale
exports. If the browser stops accepting storage, the saved copy is removed, so a reload
starts empty. Review the JSON before downloading: it includes all of your messages.
Input that no result covers, for example because it was too long, stays on the page and under
`not_assessed` in every later brief for that idea.
Provisional briefs retain unresolved decisions and are not ready to implement.

## Repository guide

| Purpose | Source |
| --- | --- |
| Product vision and delivery path | [Proposal](docs/meta-vibe-coding-proposal.md) |
| Level 0 contract and acceptance | [Level 0](docs/level-0.md) |
| Current tasks and evidence | [Work board](docs/work-board.md); closed task notes in its [archive](docs/work-board-archive.md) |
| Human/agent workflow, code, filename, and directory conventions | [Contributing](CONTRIBUTING.md) |
| Shared coding-agent instructions | [AGENTS.md](AGENTS.md) |
| Natural writing and documentation size | [Writing guide](docs/writing-guide.md) |
| Architecture choices | [Decisions](docs/decisions.md) |

Source lives in `src/meta_vibe_coding/`, checks in `tests/`, and useful recorded
evidence in `artifacts/`. Prefer these existing locations over new folders or
routine handoff documents. Multiple contributors can build the repository without
adding multi-agent orchestration to the Level 0 product.
