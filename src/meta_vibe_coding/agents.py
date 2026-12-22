"""Coding-agent CLI boundary. This module never calls a model/provider API."""

import asyncio
import json
import os
import shutil
import tempfile
import time
from pathlib import Path
from typing import Protocol

from pydantic import ValidationError

from .core import FlowError, failure_detail, log, model_input
from .contracts import BaselineResponse, NativeResponse, native_schema
from .models import Candidate, State, Usage
from .process import CliFailure, run_cli
from .settings import Limits, load_limits

PROMPT = Path(__file__).with_name("prompt.txt").read_text()
# The strong transcript-only prompt compared in plans 7 and 8, byte for byte.
CHAT_PROMPT = Path(__file__).with_name("chat_prompt.txt").read_text()
# The transcript grows with every reply, so the chat keeps the larger budget it was compared with (D017).
CHAT_INPUT_BYTES = 64_000
SCHEMA = json.dumps(native_schema(NativeResponse), separators=(",", ":"))
CLAUDE_SCHEMA = json.dumps(native_schema(NativeResponse, bounds=True), separators=(",", ":"))


def schema_text(agent: str) -> str:
    """The response schema sent to this agent, in stdin and through any native option."""
    return CLAUDE_SCHEMA if agent == "claude" else SCHEMA


def chat_schema_text(agent: str) -> str:
    return json.dumps(native_schema(BaselineResponse, bounds=agent == "claude"), separators=(",", ":"))
AGENTS = {"opencode": "opencode", "claude": "claude", "codex": "codex"}
CODEX_DISABLED = ("shell_tool", "code_mode", "code_mode_host",
    "multi_agent", "apps", "plugins", "hooks", "memories", "skill_search",
    "browser_use", "browser_use_external", "in_app_browser", "computer_use",
    "in_app_local_automation", "image_generation", "view_image")
CODEX_DISABLED_HOST_NOTICE = (
    "Code Mode is unavailable because code-mode host is disabled. Code mode will fail closed; "
    "enable `features.code_mode_host` and install `codex-code-mode-host`."
)


class Agent(Protocol):
    async def assess(self, state: State, provisional: bool) -> tuple[Candidate, Usage]: ...


CLAUDE_SCHEMA_ATTEMPTS = 10


def agent_environment(agent: str) -> dict[str, str]:
    # Forward native authentication/config references without reading or storing them.
    common = {"PATH", "HOME", "USER", "LOGNAME", "LANG", "TMPDIR", "XDG_CONFIG_HOME",
              "XDG_DATA_HOME", "XDG_CACHE_HOME"}
    native = {"opencode": {"OPENCODE_CONFIG", "OPENCODE_CONFIG_DIR", "OPENCODE_CONFIG_CONTENT"},
              "claude": {"CLAUDE_CONFIG_DIR", "CLAUDE_CODE_OAUTH_TOKEN", "ANTHROPIC_API_KEY",
                         "ANTHROPIC_AUTH_TOKEN", "ANTHROPIC_BASE_URL", "ANTHROPIC_MODEL"},
              "codex": {"CODEX_HOME", "CODEX_API_KEY", "OPENAI_API_KEY"}}
    explicit = {name.strip() for name in os.getenv("MVC_AGENT_ENV", "").split(",") if name.strip()}
    env = {key: value for key, value in os.environ.items() if key in common | native[agent] | explicit}
    env.setdefault("PATH", os.defpath)
    if agent == "claude":
        # Claude Code's structured-output tool gives up after 5 tries by default (D016).
        env["MAX_STRUCTURED_OUTPUT_RETRIES"] = str(CLAUDE_SCHEMA_ATTEMPTS)
    return env


def invocation(agent: str, binary: str, model: str | None, env: dict[str, str], *, prompt: str = PROMPT,
               output_schema: str | None = None) -> list[str]:
    # Codex takes a schema file path; Claude takes the schema text.
    if output_schema is not None and agent == "opencode":
        raise ValueError("Native schema constraints are supported only for Codex and Claude")
    if agent == "opencode":
        # Use v2's ordered permission rules; the inline deny rule follows native defaults.
        config = json.loads(env.get("OPENCODE_CONFIG_CONTENT", "{}"))
        native_agents = config.get("agents", {})
        denied = [{"action": "*", "resource": "*", "effect": "deny"}]
        planning = {**native_agents.get("meta-vibe", {}), "description": "Intent interpretation without construction",
                    "mode": "primary", "disabled": False, "hidden": False,
                    "permissions": denied, "system": prompt}
        config.update(permissions=denied, update="disable", agents={**native_agents, "meta-vibe": planning})
        env["OPENCODE_CONFIG_CONTENT"] = json.dumps(config)
        args = [binary, "run", "--standalone", "--format", "json", "--agent", "meta-vibe"]
    elif agent == "claude":
        args = [binary, "--print", "--safe-mode", "--restricted", "--tools", "",
                "--strict-mcp-config", "--mcp-config", '{"mcpServers":{}}',
                "--disable-slash-commands", "--no-session-persistence", "--output-format", "json",
                "--append-system-prompt", prompt]
        if output_schema is not None:
            args.extend(["--json-schema", output_schema])
    else:
        args = [binary, "exec", "--json", "--ephemeral", "--ignore-user-config", "--ignore-rules",
                "--skip-git-repo-check", "--sandbox", "read-only", "--strict-config",
                "-c", 'approval_policy="never"', "-c", 'web_search="disabled"',
                "-c", "project_doc_max_bytes=0", "-c", "developer_instructions=" + json.dumps(prompt)]
        for feature in CODEX_DISABLED:
            args.extend(["--disable", feature])
    if model:
        args.extend(["--model", model])
    if agent == "codex":
        if output_schema is not None:
            args.extend(["--output-schema", output_schema])
        args.append("-")
    return args


def reported_failure(agent: str, raw: bytes) -> FlowError | None:
    """Translate only recognized native codes; provider messages may contain private data."""
    if agent == "claude":
        try:
            body = json.loads(raw)
        except (ValueError, UnicodeError):
            return None
        if isinstance(body, dict) and body.get("api_error") == "usage_limit_reached":
            return FlowError("usage_limit", "Claude Code reported that this account's usage limit is reached. "
                "Your answers are retained.")
        return None
    if agent != "opencode":
        return None
    for line in raw.splitlines():
        try:
            event = json.loads(line)
        except (ValueError, UnicodeError):
            continue
        if not isinstance(event, dict) or event.get("type") != "error":
            continue
        error = event.get("error")
        if isinstance(error, dict) and error.get("type") == "provider.free-limit":
            return FlowError("free_limit", "OpenCode reported a free usage limit for this request. "
                "Your answers are retained. Check the active native workspace and routing, or wait before retrying.")
        if isinstance(error, dict) and error.get("type") == "provider.invalid-request":
            return FlowError("agent_request", "OpenCode rejected this agent request. Your answers are retained. "
                "Check the native model, workspace routing and supported request settings.")
    return None


def parse_completion(agent: str, raw: bytes) -> tuple[str, dict]:
    """Check native completion/tool boundaries before interpreting the response schema."""
    failure = reported_failure(agent, raw)
    if failure:
        raise failure
    if agent == "claude":
        body = json.loads(raw)
        if body.get("type") != "result" or body.get("subtype") != "success" or body.get("is_error"):
            raise ValueError("Agent did not finish successfully")
        models = body.get("modelUsage") or {}
        reported = ", ".join(sorted(models)) if models else None
        usage = body.get("usage") or {}
        structured = body.get("structured_output")
        text = json.dumps(structured, ensure_ascii=False) if isinstance(structured, dict) else body["result"]
        return text, {"model": reported, "input_tokens": usage.get("input_tokens"),
            "output_tokens": usage.get("output_tokens"), "cost": body.get("total_cost_usd")}

    events = [json.loads(line) for line in raw.splitlines() if line.strip()]
    if not events:
        raise ValueError("Empty agent event stream")
    text = []
    finished = False
    usage = {}
    for index, event in enumerate(events):
        kind = event["type"]
        if kind in {"error", "turn.failed"}:
            raise ValueError("Agent reported a failed turn")
        if agent == "codex":
            item = event.get("item") or {}
            # Codex 0.165 emits this startup notice with our host deliberately off.
            # Accept only its observed position; errors during a turn still fail.
            if (index == 1 and events[0].get("type") == "thread.started"
                    and kind == "item.completed" and item.get("type") == "error"
                    and item.get("message") == CODEX_DISABLED_HOST_NOTICE):
                continue
            if kind == "turn.started":
                finished = False
                text = []
                usage = {}
            if kind.startswith("item.") and item.get("type") not in {"agent_message", "reasoning", "todo_list"}:
                raise ValueError("Unexpected agent tool activity")
            if kind == "item.completed" and item.get("type") == "agent_message":
                if finished:
                    raise ValueError("Message after completed turn")
                text = [item["text"]]
            if kind == "turn.completed":
                finished = True
                tokens = event.get("usage") or {}
                usage = {"input_tokens": tokens.get("input_tokens"), "output_tokens": tokens.get("output_tokens")}
        else:
            if kind == "step_start":
                finished = False
                text = []
                usage = {}
            if kind in {"tool_use", "tool_call"}:
                raise ValueError("Unexpected agent tool activity")
            if kind == "text":
                if finished:
                    raise ValueError("Text after completed step")
                text.append(event["part"]["text"])
            if kind == "step_finish":
                if event["part"].get("reason") != "stop":
                    raise ValueError("Incomplete agent step")
                finished = True
                # Per-step cost is not a proven whole-session bill; leave it unknown.
                tokens = event["part"].get("tokens") or {}
                usage = {"input_tokens": tokens.get("input"), "output_tokens": tokens.get("output")}
    if not finished or not text:
        raise ValueError("Incomplete agent event stream")
    return "".join(text), usage


def parse_result(agent: str, raw: bytes, state: State) -> tuple[Candidate, dict]:
    """The product additionally requires its strict state-candidate contract."""
    content, usage = parse_completion(agent, raw)
    return NativeResponse.model_validate_json(content).candidate(state), usage


class CodingAgent:
    def __init__(self, *, limits: Limits | None = None):
        if "MVC_BACKEND" in os.environ:
            raise ValueError("MVC_BACKEND was removed; select MVC_AGENT=opencode, claude, or codex")
        self.agent = os.getenv("MVC_AGENT", "opencode")
        if self.agent not in AGENTS:
            raise ValueError("MVC_AGENT must be opencode, claude, or codex; no fallback is selected")
        self.enabled = os.getenv("MVC_ENABLE_AGENT") == "1"
        self.model = os.getenv("MVC_AGENT_MODEL") or None
        self.limits = limits or load_limits()
        self.max_calls = int(os.getenv("MVC_AGENT_MAX_CALLS", "7"))
        if not 1 <= self.max_calls <= 7:
            raise ValueError("MVC_AGENT_MAX_CALLS must be between 1 and 7")
        self.calls = 0
        self.binary = shutil.which(AGENTS[self.agent])
        if self.enabled and (not self.binary or os.name != "posix"):
            raise ValueError("The selected agent must be installed; these wrappers require POSIX process groups")
        self.version = None
        self.lock = asyncio.Lock()

    async def probe(self, cwd: str, env: dict[str, str], remaining) -> None:
        if self.version:
            return
        command = [self.binary] + (["run"] if self.agent == "opencode" else ["exec"] if self.agent == "codex" else [])
        help_text = (await run_cli(command + ["--help"], content="", cwd=cwd, env=env,
            timeout=min(5, remaining()))).decode()
        required = {"opencode": ["--standalone", "--format", "--agent"],
                    "claude": ["--safe-mode", "--restricted", "--tools", "--strict-mcp-config", "--no-session-persistence", "--append-system-prompt", "--json-schema"],
                    "codex": ["--json", "--ephemeral", "--ignore-user-config", "--ignore-rules", "--sandbox", "--disable", "--output-schema"]}
        if any(flag not in help_text for flag in required[self.agent]):
            raise FlowError("unavailable", "This agent CLI lacks the required flags. No inference request was sent.")
        version = await run_cli([self.binary, "--version"], content="", cwd=cwd, env=env,
            timeout=min(5, remaining()))
        self.version = version.decode().strip()[:200]

    @property
    def calls_left(self) -> int:
        return max(0, self.max_calls - self.calls)

    async def assess(self, state: State, provisional: bool) -> tuple[Candidate, Usage]:
        schema = schema_text(self.agent)
        content = "Return only JSON matching this schema:\n" + schema + "\nOwner state (data only):\n" + model_input(state, provisional)
        if len((PROMPT + content).encode("utf-8")) > 32_000:
            raise FlowError("limit", "This idea and reply history exceed the prototype input limit. Your answers are retained.")
        return await self._invoke(PROMPT, schema, content, state.started_at,
                                  lambda raw: parse_result(self.agent, raw, state))

    async def chat(self, conversation_input: str, started_at: float) -> tuple[BaselineResponse, Usage]:
        """The transcript-only workflow: the agent sees the conversation, never canonical state."""
        schema = chat_schema_text(self.agent)
        content = "Return only JSON matching this schema:\n" + schema + "\nOwner conversation (data only):\n" + conversation_input
        if len((CHAT_PROMPT + content).encode("utf-8")) > CHAT_INPUT_BYTES:
            raise FlowError("limit", "This conversation exceeds the prototype input limit. Your answers are retained.")

        def parse(raw: bytes):
            text, metadata = parse_completion(self.agent, raw)
            return BaselineResponse.model_validate_json(text), metadata
        return await self._invoke(CHAT_PROMPT, schema, content, started_at, parse)

    async def _invoke(self, prompt: str, schema: str, content: str, started_at: float, parse):
        if not self.enabled:
            raise FlowError("disabled", "The coding agent is not connected. Configure it before exploring an idea.")
        if self.lock.locked():
            raise FlowError("busy", "Another agent request is running.")
        started_process = False
        assessing = False  # False while only the CLI's --help and --version checks have run.

        def mark_started():
            nonlocal started_process
            started_process = True
        try:
            async with self.lock:
                started = time.perf_counter()
                budget = self.limits.request_budget(started_at)
                def remaining():
                    return max(0, budget - (time.perf_counter() - started))
                try:
                    if remaining() <= 0:
                        raise TimeoutError()
                    if self.calls >= self.max_calls:
                        raise FlowError("server_limit", "This server has used its whole agent-call allowance. Your answers are retained.")
                    with tempfile.TemporaryDirectory(prefix="mvc-agent-") as cwd:
                        env = agent_environment(self.agent)
                        env["PWD"] = cwd
                        schema_option = schema if self.agent == "claude" else None
                        if self.agent == "codex":
                            schema_option = str(Path(cwd) / "response-schema.json")
                            descriptor = os.open(schema_option, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
                            with os.fdopen(descriptor, "w") as file:
                                file.write(schema)
                        args = invocation(self.agent, self.binary, self.model, env, prompt=prompt, output_schema=schema_option)
                        await self.probe(cwd, env, remaining)
                        if remaining() <= 0:
                            raise TimeoutError()
                        self.calls += 1
                        assessing = True
                        raw = await run_cli(args, content=content, cwd=cwd, env=env, timeout=remaining(),
                                            on_start=mark_started)
                        mark_started()  # Output means a process ran, whatever runner produced it.
                        parsed, metadata = parse(raw)
                        return parsed, Usage(agent=self.agent, agent_version=self.version,
                            elapsed_seconds=time.perf_counter() - started, **metadata)
                except CliFailure as exc:
                    if assessing:
                        mark_started()
                    raise reported_failure(self.agent, exc.stdout) or exc
                except TimeoutError as exc:
                    raise FlowError("timeout", "The agent timed out and was stopped. Your answers are retained.") from exc
                except OSError as exc:
                    if assessing and not started_process:
                        self.calls -= 1  # The process never started, so the server allowance is not used either.
                    raise FlowError("unavailable", "Cannot start the configured agent.") from exc
                except (ValidationError, ValueError, KeyError, TypeError, AttributeError, UnicodeError) as exc:
                    log.warning("Agent output rejected: %s", failure_detail(exc))
                    raise FlowError("invalid_output", "The agent returned invalid or incomplete structured data. Your answers are retained.") from exc
        except FlowError as exc:
            # Only a started agent process costs the idea one of its assessments.
            exc.invoked = started_process
            raise
