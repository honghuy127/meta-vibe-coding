"""Coding-agent contracts and failure checks; no installed agent inference."""

import asyncio
import json
import os
import sys
import time
import tomllib

import anyio
import pytest
from fastapi.testclient import TestClient

from meta_vibe_coding import agents as module
from meta_vibe_coding import process, settings
from meta_vibe_coding.app import create_app
from meta_vibe_coding.contracts import ChatReply
from meta_vibe_coding.core import FlowError
from meta_vibe_coding.models import ChatSession, ChatTurn
from test_chat import reply

IDEA = "Fictional idea"


def ask(agent, idea=IDEA):
    return asyncio.run(agent.chat(idea, time.time()))


def output(agent):
    content = reply().model_dump_json()
    if agent == "claude":
        return json.dumps({"type": "result", "subtype": "success", "is_error": False,
            "result": content, "modelUsage": {"reported-model": {}},
            "usage": {"input_tokens": 10, "output_tokens": 20}, "total_cost_usd": 0.01}).encode()
    if agent == "codex":
        events = [{"type": "thread.started", "thread_id": "fictional"},
            {"type": "item.completed", "item": {"type": "agent_message", "text": content}},
            {"type": "turn.completed", "usage": {"input_tokens": 10, "output_tokens": 20}}]
    else:
        events = [{"type": "step_start", "part": {}},
            {"type": "text", "part": {"text": content}},
            {"type": "step_finish", "part": {"reason": "stop", "tokens": {"input": 10, "output": 20}}}]
    return "\n".join(json.dumps(event) for event in events).encode()


@pytest.fixture
def configured(monkeypatch):
    monkeypatch.delenv("MVC_BACKEND", raising=False)
    monkeypatch.setenv("MVC_ENABLE_AGENT", "1")
    monkeypatch.setenv("MVC_AGENT_MAX_CALLS", "1")
    monkeypatch.delenv("MVC_AGENT_MODEL", raising=False)
    monkeypatch.setattr(module.shutil, "which", lambda name: f"/test/{name}")


def parsed(agent, raw):
    return ChatReply.model_validate_json(module.parse_completion(agent, raw)[0])


def help_text():
    return b"--standalone --format --agent --safe-mode --restricted --tools --strict-mcp-config --no-session-persistence --append-system-prompt --json-schema --json --ephemeral --ignore-user-config --ignore-rules --sandbox --disable --output-schema"


@pytest.mark.parametrize("agent", ["opencode", "claude", "codex"])
def test_three_agents_share_one_contract_and_delegate_models(configured, monkeypatch, agent):
    monkeypatch.setenv("MVC_AGENT", agent)
    monkeypatch.setenv("UNRELATED_SECRET", "do-not-inherit")
    calls = []
    async def runner(args, **kwargs):
        calls.append((args, kwargs))
        assert "UNRELATED_SECRET" not in kwargs["env"]
        assert IDEA not in json.dumps(args)
        assert not os.path.exists(os.path.join(kwargs["cwd"], "AGENTS.md"))
        if "--help" in args: return help_text()
        if "--version" in args: return b"test-agent 1.0"
        assert IDEA in kwargs["content"]
        assert "--model" not in args, "Default model selection belongs to the coding agent"
        if agent == "opencode":
            config = json.loads(kwargs["env"]["OPENCODE_CONFIG_CONTENT"])
            assert config["permissions"] == [{"action": "*", "resource": "*", "effect": "deny"}]
            assert config["agents"]["meta-vibe"]["permissions"] == config["permissions"]
            assert config["agents"]["meta-vibe"]["system"] == module.PROMPT
            assert "--standalone" in args and "--auto" not in args
        elif agent == "claude":
            assert args[args.index("--tools") + 1] == ""
            assert "--safe-mode" in args and "--bare" not in args
            assert args[args.index("--mcp-config") + 1] == '{"mcpServers":{}}'
            assert args[args.index("--append-system-prompt") + 1] == module.PROMPT
            assert args[args.index("--json-schema") + 1] == module.schema_text("claude")
        else:
            assert args[args.index("--sandbox") + 1] == "read-only"
            assert "shell_tool" in args and "code_mode_host" in args
            assert "--ignore-user-config" in args and args[-1] == "-"
            schema_path = args[args.index("--output-schema") + 1]
            with open(schema_path) as schema_file:
                assert schema_file.read() == module.schema_text("codex")
            assert os.stat(schema_path).st_mode & 0o777 == 0o600
            assert IDEA not in module.schema_text("codex")
            policy = next(arg for arg in args if arg.startswith("developer_instructions="))
            assert tomllib.loads(policy)["developer_instructions"] == module.PROMPT
        assert module.PROMPT not in kwargs["content"], "Stewardship policy belongs in the native trusted instruction surface"
        return output(agent)
    monkeypatch.setattr(module, "run_cli", runner)
    wrapper = module.CodingAgent()
    answer, usage = ask(wrapper)
    assert answer == reply() and usage.agent == agent
    assert usage.input_tokens == 10 and usage.output_tokens == 20
    assert usage.model == ("reported-model" if agent == "claude" else None)
    assert wrapper.calls == 1 and len(calls) == 3
    assert not os.path.exists(calls[-1][1]["cwd"])
    with pytest.raises(FlowError) as error: ask(wrapper, "New tab")
    # The server allowance is separate from the idea's, and a refusal starts no process.
    assert error.value.code == "server_limit" and error.value.invoked is False and len(calls) == 3
    assert wrapper.calls_left == 0


def test_an_oversized_conversation_stops_before_any_process_and_keeps_the_reply(configured, monkeypatch):
    monkeypatch.setenv("MVC_AGENT", "codex")
    async def forbidden(*args, **kwargs): raise AssertionError("Input cap must precede help, version and inference")
    monkeypatch.setattr(module, "run_cli", forbidden)
    session = ChatSession(conversation=[ChatTurn(role="owner", text="Manage equipment loans. " * 300)] * 9)
    wrapper = module.CodingAgent()
    with TestClient(create_app(wrapper)) as client:
        body = client.post("/api/chat", json={"session": session.model_dump(), "request_id": "oversized",
            "answer": "Only coworkers should see records."}).json()
    assert body["error"]["code"] == "too_long" and body["error"]["retry"] is False
    assert "shorter entry" in body["error"]["next_action"], "The idea is not over"
    assert body["session"]["calls_used"] == wrapper.calls == 0, "No process started, so no assessment is used"
    assert body["session"] == session.model_dump(), "An entry that can never be sent must not block the next one"


@pytest.mark.parametrize("agent", ["opencode", "claude", "codex"])
def test_disabled_wrapper_never_starts_a_process(monkeypatch, agent):
    monkeypatch.setenv("MVC_AGENT", agent)
    monkeypatch.delenv("MVC_ENABLE_AGENT", raising=False)
    async def forbidden(*args, **kwargs): raise AssertionError("Must not invoke a disabled agent")
    monkeypatch.setattr(module, "run_cli", forbidden)
    wrapper = module.CodingAgent()
    with pytest.raises(FlowError) as error: ask(wrapper)
    assert error.value.code == "disabled"


@pytest.mark.parametrize("name,value", [("MVC_AGENT", "ollama"), ("MVC_AGENT", "commercial_api"),
    ("MVC_AGENT", "unknown"), ("MVC_BACKEND", "ollama"), ("MVC_AGENT_MAX_CALLS", "0"), ("MVC_AGENT_MAX_CALLS", "8")])
def test_removed_or_invalid_routes_fail_closed(monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(ValueError): module.CodingAgent()


@pytest.mark.parametrize("agent", ["opencode", "claude", "codex"])
@pytest.mark.parametrize("failure", ["malformed", "missing_completion", "refusal", "schema", "tools"])
def test_incomplete_refused_or_invalid_output_is_rejected(agent, failure):
    raw = output(agent)
    if failure == "malformed": raw = b"not-json"
    elif agent == "claude":
        data = json.loads(raw)
        if failure == "missing_completion": data["subtype"] = "error_max_turns"
        if failure == "refusal": data["is_error"] = True
        if failure == "schema": data["result"] = "{}"
        if failure == "tools": data["result"] = "Unexpected tool result"
        raw = json.dumps(data).encode()
    else:
        events = [json.loads(line) for line in raw.splitlines()]
        if failure == "missing_completion": events.pop()
        if failure == "refusal": events.append({"type": "error"})
        if failure == "schema":
            if agent == "codex": events[1]["item"]["text"] = "{}"
            else: events[1]["part"]["text"] = "{}"
        if failure == "tools":
            events.insert(1, {"type": "item.started", "item": {"type": "command_execution"}} if agent == "codex" else {"type": "tool_use"})
        raw = "\n".join(json.dumps(event) for event in events).encode()
    with pytest.raises((ValueError, KeyError, TypeError)):
        parsed(agent, raw)


CODEX_HOST_NOTICE = {"type": "item.completed", "item": {"type": "error", "message":
    "Code Mode is unavailable because code-mode host is disabled. Code mode will fail closed; "
    "enable `features.code_mode_host` and install `codex-code-mode-host`."}}


def test_codex_disabled_host_notice_preserves_completed_assessment(configured, monkeypatch):
    monkeypatch.setenv("MVC_AGENT", "codex")
    calls = []
    async def runner(args, **kwargs):
        if "--help" in args: return help_text()
        if "--version" in args: return b"codex-cli 0.165.0"
        calls.append(args)
        events = [json.loads(line) for line in output("codex").splitlines()]
        events[1:1] = [CODEX_HOST_NOTICE, {"type": "turn.started"}]
        return "\n".join(json.dumps(event) for event in events).encode()
    monkeypatch.setattr(module, "run_cli", runner)
    with TestClient(create_app()) as client:
        session = client.post("/api/chat/start", json={"idea": IDEA}).json()
        response = client.post("/api/chat", json={"session": session, "request_id": "host-disabled"}).json()
    assert response["error"] is None and response["session"]["result"] is not None
    assert response["usage"]["input_tokens"] == 10 and len(calls) == 1
    assert "code_mode_host" in calls[0] and "--enable" not in calls[0]


@pytest.mark.parametrize("failure", ["other_notice", "during_turn", "missing_completion", "tool", "failed_turn"])
def test_codex_startup_notice_does_not_hide_errors_or_tool_activity(failure):
    events = [json.loads(line) for line in output("codex").splitlines()]
    notice = json.loads(json.dumps(CODEX_HOST_NOTICE))
    events[1:1] = [notice, {"type": "turn.started"}]
    if failure == "other_notice": notice["item"]["message"] = "Another native error"
    if failure == "during_turn": events[1:3] = [events[2], events[1]]
    if failure == "missing_completion": events.pop()
    if failure == "tool": events.insert(3, {"type": "item.started", "item": {"type": "command_execution"}})
    if failure == "failed_turn": events[-1] = {"type": "turn.failed"}
    raw = "\n".join(json.dumps(event) for event in events).encode()
    with pytest.raises(ValueError): parsed("codex", raw)


def test_native_auth_references_and_explicit_env_are_forwarded_without_old_mvc_keys(monkeypatch):
    monkeypatch.setenv("ANTHROPIC_API_KEY", "fictional-native-key")
    monkeypatch.setenv("MVC_API_KEY", "obsolete-key")
    monkeypatch.setenv("UNRELATED_SECRET", "private")
    monkeypatch.setenv("CUSTOM_AGENT_SETTING", "fictional")
    monkeypatch.setenv("MVC_AGENT_ENV", "CUSTOM_AGENT_SETTING")
    env = module.agent_environment("claude")
    assert env["ANTHROPIC_API_KEY"] == "fictional-native-key"
    assert env["CUSTOM_AGENT_SETTING"] == "fictional"
    assert "MVC_API_KEY" not in env and "UNRELATED_SECRET" not in env


def test_opencode_inline_routing_is_preserved_beneath_planning_policy(monkeypatch):
    native = {"model": "local/fictional", "provider": {"local": {"options": {"baseURL": "http://localhost:9999"}}},
              "permission": {"bash": "allow"}, "agents": {"meta-vibe": {"disabled": True}}}
    monkeypatch.setenv("OPENCODE_CONFIG_CONTENT", json.dumps(native))
    env = module.agent_environment("opencode")
    module.invocation("opencode", "/test/opencode", None, env)
    effective = json.loads(env["OPENCODE_CONFIG_CONTENT"])
    assert effective["model"] == native["model"] and effective["provider"] == native["provider"]
    assert effective["permissions"] == [{"action": "*", "resource": "*", "effect": "deny"}]
    assert effective["agents"]["meta-vibe"]["disabled"] is False


@pytest.mark.parametrize("agent", ["opencode", "codex"])
@pytest.mark.parametrize("suffix", ["new_start", "late_text"])
def test_completion_cannot_be_reused_after_a_later_start_or_message(agent, suffix):
    raw = output(agent)
    if suffix == "new_start":
        extra = {"type": "turn.started" if agent == "codex" else "step_start"}
    elif agent == "codex":
        extra = {"type": "item.completed", "item": {"type": "agent_message", "text": "{}"}}
    else:
        extra = {"type": "text", "part": {"text": "{}"}}
    with pytest.raises(ValueError): parsed(agent, raw + b"\n" + json.dumps(extra).encode())


@pytest.mark.parametrize("failure", ["flags", "timeout", "spawn_timeout", "invalid_output", "help_expiry"])
def test_failures_preserve_allowance_and_deadlines(configured, monkeypatch, failure):
    monkeypatch.setenv("MVC_AGENT", "opencode")
    calls = []
    async def runner(args, **kwargs):
        calls.append(args)
        if "--help" in args:
            if failure == "help_expiry": await asyncio.sleep(0.03)
            return b"old CLI" if failure == "flags" else help_text()
        if "--version" in args: return b"test 1.0"
        if failure == "timeout": kwargs["on_start"]()
        if "timeout" in failure: raise TimeoutError()
        return b"secret-invalid-output"
    monkeypatch.setattr(module, "run_cli", runner)
    wrapper = module.CodingAgent(limits=settings.Limits(0.02, 1800) if failure == "help_expiry" else None)
    with pytest.raises(FlowError) as error: ask(wrapper)
    assert "secret-invalid-output" not in error.value.message
    assert wrapper.calls == (0 if failure in {"flags", "spawn_timeout", "help_expiry"} else 1)
    assert not wrapper.lock.locked()


def test_shared_limits_and_config_disclosure(monkeypatch):
    monkeypatch.setenv("MVC_REQUEST_TIMEOUT_SECONDS", "600")
    monkeypatch.setenv("MVC_SESSION_TIMEOUT_SECONDS", "3600")
    monkeypatch.delenv("MVC_ENABLE_AGENT", raising=False)
    assert settings.load_limits() == settings.Limits(600, 3600)
    with TestClient(create_app()) as client:
        config = client.get("/api/config").json()
        assert config["agent"] == "opencode" and config["enabled"] is False
        assert set(config["implemented_agents"]) == {"opencode", "claude", "codex"}
        assert config["limits"]["request_seconds"] == 600
        session = {**client.post("/api/chat/start", json={"idea": IDEA}).json(), "started_at": time.time() - 3601}
        response = client.post("/api/chat", json={"session": session, "request_id": "expired", "answer": "Keep this reply"}).json()
        assert response["error"]["code"] == "limit"
        assert response["session"]["conversation"][-1]["text"] == "Keep this reply"


@pytest.mark.parametrize("name,value", [("MVC_REQUEST_TIMEOUT_SECONDS", "0"), ("MVC_REQUEST_TIMEOUT_SECONDS", "NaN"),
    ("MVC_SESSION_TIMEOUT_SECONDS", "-1"), ("MVC_SESSION_TIMEOUT_SECONDS", "1")])
def test_invalid_limits_are_rejected(monkeypatch, name, value):
    monkeypatch.setenv(name, value)
    with pytest.raises(ValueError): settings.load_limits()


def test_session_remaining_time_caps_request(monkeypatch):
    monkeypatch.setattr(settings.time, "time", lambda: 2000)
    limits = settings.Limits(300, 1800)
    assert limits.request_budget(250) == 50
    assert limits.request_budget(200) == 0


def test_subprocess_streams_timeout_and_output_limit(tmp_path):
    async def check():
        kwargs = {"content": "fictional input", "cwd": str(tmp_path), "env": {"PATH": os.defpath}}
        raw = await process.run_cli([sys.executable, "-c", "import sys; print(sys.stdin.read())"], timeout=5, **kwargs)
        assert raw == b"fictional input\n"
        with pytest.raises(TimeoutError):
            await process.run_cli([sys.executable, "-c", "import time; time.sleep(10)"], timeout=0.02, **kwargs)
        with pytest.raises(FlowError):
            await process.run_cli([sys.executable, "-c", "print('x'*1000001)"], timeout=5, **kwargs)
    asyncio.run(check())


def test_cleaning_up_an_agent_that_just_exited_does_not_hide_what_happened(monkeypatch, tmp_path):
    real = os.killpg

    def as_macos_reports_an_unreaped_group(pid, signal):
        real(pid, signal)
        raise PermissionError(1, "Operation not permitted")
    monkeypatch.setattr(process.os, "killpg", as_macos_reports_an_unreaped_group)
    with pytest.raises(TimeoutError):
        asyncio.run(process.run_cli([sys.executable, "-c", "import time; time.sleep(10)"], content="",
            cwd=str(tmp_path), env={"PATH": os.defpath}, timeout=0.3))


def test_an_agent_that_cannot_be_stopped_is_reported_and_not_waited_for(monkeypatch, tmp_path, caplog):
    def refuse(pid, signal):
        raise PermissionError(1, "Operation not permitted")
    monkeypatch.setattr(process.os, "killpg", refuse)
    monkeypatch.setattr(process, "STOP_SECONDS", 0.05)

    async def check():
        started = time.perf_counter()
        with pytest.raises(FlowError) as failed:
            await process.run_cli([sys.executable, "-c", "import time; time.sleep(1)"], content="",
                cwd=str(tmp_path), env={"PATH": os.defpath}, timeout=0.3)
        assert failed.value.code == "still_running" and failed.value.payload()["retry"]
        assert "may still be running" in failed.value.message
        return time.perf_counter() - started
    assert asyncio.run(check()) < 0.9
    assert "could not be stopped" in caplog.text


@pytest.mark.parametrize("usable", [True, False])
def test_an_unusable_reply_does_not_hide_that_a_process_may_still_run(configured, monkeypatch, usable):
    async def runner(args, on_start=None, on_survivor=None, **kwargs):
        if on_start is None:
            return help_text()
        on_start()
        on_survivor(4242)
        return output("codex") if usable else b"not JSON"
    monkeypatch.setenv("MVC_AGENT", "codex")
    monkeypatch.setattr(module, "run_cli", runner)
    if usable:
        assert ask(module.CodingAgent())  # A complete result stands.
        return
    with pytest.raises(FlowError) as failed:
        ask(module.CodingAgent())
    assert failed.value.code == "still_running" and failed.value.invoked and not failed.value.payload()["stopped"]


def test_a_later_failure_does_not_say_stopped_while_a_process_may_still_run(configured, monkeypatch):
    alive = True

    async def runner(args, on_start=None, on_survivor=None, **kwargs):
        if on_start is None:
            return help_text()
        on_start()
        on_survivor(4242)
        return output("codex")
    monkeypatch.setenv("MVC_AGENT", "codex")
    monkeypatch.setattr(module, "run_cli", runner)
    monkeypatch.setattr(module, "group_exists", lambda pid: alive)
    with TestClient(create_app(module.CodingAgent())) as client:
        session = client.post("/api/chat/start", json={"idea": IDEA}).json()
        session = client.post("/api/chat", json={"session": session, "request_id": "1"}).json()["session"]
        send = {"session": session, "request_id": "2", "answer": "Members only."}
        session["conversation"][:0] = [{"role": "owner", "text": "x" * 7_999}] * 8
        error = client.post("/api/chat", json=send).json()["error"]
        assert error["code"] == "too_long" and not error["stopped"] and not error["ran"]
        body = client.post("/api/chat", json={"idea": 1}).json()["failure"]
        assert not body["stopped"]
        alive = False
        assert client.post("/api/chat", json=send).json()["error"]["stopped"]


def test_another_request_does_not_hide_that_the_first_left_a_process(configured, monkeypatch):
    async def check():
        agent = module.CodingAgent()

        async def runner(args, on_start=None, on_survivor=None, **kwargs):
            if on_start is None:
                return help_text()
            on_start()
            with pytest.raises(FlowError, match="Another agent request"):
                await agent.chat(IDEA, time.time())
            assert not agent.still_running
            on_survivor(4242)
            return b"not JSON"
        monkeypatch.setattr(module, "run_cli", runner)
        with pytest.raises(FlowError) as failed:
            await agent.chat(IDEA, time.time())
        assert failed.value.code == "still_running" and agent.still_running
    monkeypatch.setenv("MVC_AGENT", "codex")
    monkeypatch.setattr(module, "group_exists", lambda pid: True)
    asyncio.run(check())


def test_a_forced_stop_names_the_process_it_could_not_see_end(monkeypatch, tmp_path, caplog):
    real, pids = os.killpg, []

    def refuse(pid, signal):
        pids.append(pid)
        raise PermissionError(1, "Operation not permitted")
    monkeypatch.setattr(process.os, "killpg", refuse)

    async def check():
        with anyio.CancelScope() as scope:
            asyncio.get_running_loop().call_later(0.3, scope.cancel)
            await process.run_cli([sys.executable, "-c", "import time; time.sleep(3)"], content="", cwd=str(tmp_path),
                env={"PATH": os.defpath}, timeout=5)
    asyncio.run(check())
    real(pids[0], 9)
    assert f"agent process {pids[0]} was seen to end" in caplog.text


def test_a_request_cancelled_with_the_server_stops_the_agent_and_its_children(tmp_path):
    child = "import time; time.sleep(3)"
    script = (f"import os, subprocess, sys, time; subprocess.Popen([sys.executable, '-c', '{child}']); "
              "open('group', 'w').write(str(os.getpgrp())); time.sleep(3)")

    async def check():
        with anyio.CancelScope() as scope:  # As the server does: every later await in it is cancelled too.
            asyncio.get_running_loop().call_later(0.5, scope.cancel)
            await process.run_cli([sys.executable, "-c", script], content="", cwd=str(tmp_path),
                env={"PATH": os.defpath}, timeout=5)
        await asyncio.sleep(0.2)
    asyncio.run(check())
    with pytest.raises(ProcessLookupError):
        os.killpg(int((tmp_path / "group").read_text()), 9)


def test_a_child_with_its_own_output_is_reported_when_it_survives(monkeypatch, tmp_path):
    real = os.killpg

    def refuse(pid, signal):
        raise PermissionError(1, "Operation not permitted")
    monkeypatch.setattr(process.os, "killpg", refuse)
    monkeypatch.setattr(process, "STOP_SECONDS", 0.2)
    script = ("import os, subprocess, sys; subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(3)'], "
              "stdin=-3, stdout=-3, stderr=-3); print(os.getpgrp())")
    survivors = []
    raw = asyncio.run(process.run_cli([sys.executable, "-c", script], content="", cwd=str(tmp_path),
        env={"PATH": os.defpath}, timeout=5, on_survivor=survivors.append))
    real(int(raw), 9)
    assert survivors == [int(raw)]


@pytest.mark.parametrize("refused", [True, False])
def test_a_process_left_behind_by_the_agent_is_stopped_or_reported(monkeypatch, tmp_path, refused):
    """The agent itself has ended, but one it started holds the output open past the deadline."""
    real = os.killpg

    def refuse(pid, signal):
        raise PermissionError(1, "Operation not permitted")
    if refused:
        monkeypatch.setattr(process.os, "killpg", refuse)
    monkeypatch.setattr(process, "STOP_SECONDS", 0.3)
    child = "import time; time.sleep(3)"
    script = f"import os, subprocess, sys; subprocess.Popen([sys.executable, '-c', '{child}']); open('group', 'w').write(str(os.getpgrp()))"
    with pytest.raises(FlowError if refused else TimeoutError) as failed:
        asyncio.run(process.run_cli([sys.executable, "-c", script], content="",
            cwd=str(tmp_path), env={"PATH": os.defpath}, timeout=0.8))
    group = int((tmp_path / "group").read_text())
    if refused:
        assert failed.value.code == "still_running"
        real(group, 9)
    else:
        with pytest.raises(ProcessLookupError):
            real(group, 0)


def test_subprocess_creation_is_bounded_and_zero_budget_never_spawns(monkeypatch, tmp_path):
    calls = []
    async def slow_spawn(*args, **kwargs):
        calls.append(args)
        await asyncio.sleep(10)
    monkeypatch.setattr(process.asyncio, "create_subprocess_exec", slow_spawn)
    async def check():
        kwargs = {"content": "", "cwd": str(tmp_path), "env": {}}
        with pytest.raises(TimeoutError): await process.run_cli(["fictional"], timeout=0, **kwargs)
        assert not calls
        with pytest.raises(TimeoutError): await process.run_cli(["fictional"], timeout=0.02, **kwargs)
        assert len(calls) == 1
    asyncio.run(check())


@pytest.mark.parametrize("exit_failure", [False, True])
@pytest.mark.parametrize("native_code,expected_code,message", [
    ("provider.free-limit", "free_limit", "free usage limit"),
    ("provider.invalid-request", "agent_request", "rejected this agent request")])
def test_known_native_errors_retain_reply_without_retry_or_provider_text(configured, monkeypatch, exit_failure, native_code, expected_code, message):
    monkeypatch.setenv("MVC_AGENT", "opencode")
    raw = json.dumps({"type": "error", "error": {"type": native_code, "message": "private-provider-details"}}).encode()
    calls = []
    async def runner(args, **kwargs):
        if "--help" in args: return help_text()
        if "--version" in args: return b"test 1.0"
        calls.append(args)
        if exit_failure: raise process.CliFailure(raw)
        return raw
    monkeypatch.setattr(module, "run_cli", runner)
    wrapper = module.CodingAgent()
    with TestClient(create_app(wrapper)) as client:
        session = client.post("/api/chat/start", json={"idea": IDEA}).json()
        response = client.post("/api/chat", json={"session": session, "request_id": "free-limit", "answer": "Keep this correction"}).json()
    # The server's only allowed call is used, so a restart comes before any retry.
    assert response["error"]["code"] == ("server_limit" if wrapper.calls_left == 0 else expected_code)
    assert message in response["error"]["message"]
    assert "private-provider-details" not in json.dumps(response)
    assert response["session"]["conversation"][-1]["text"] == "Keep this correction"
    assert response["session"]["result"] is None and response["usage"] is None
    assert len(calls) == wrapper.calls == 1 and not wrapper.lock.locked()


@pytest.mark.parametrize("raw", [b"private-not-json", b"null", b"[]",
    b'{"type":"error","error":"private-details"}',
    b'{"type":"error","error":{"type":"unknown","message":"private-details"}}'])
def test_unrecognized_process_errors_remain_generic(raw):
    assert module.reported_failure("opencode", raw) is None
    assert module.reported_failure("claude", raw) is None
    assert "private" not in process.CliFailure(raw).message


def test_nonzero_process_preserves_bounded_stdout_for_error_classification(tmp_path):
    with pytest.raises(process.CliFailure) as error:
        asyncio.run(process.run_cli([sys.executable, "-c", "import sys; print('fictional'); sys.exit(1)"],
            content="", cwd=str(tmp_path), env={"PATH": os.defpath}, timeout=5))
    assert error.value.stdout == b"fictional\n" and "fictional" not in str(error.value)


def test_claude_structured_output_is_used_and_fenced_text_stays_rejected():
    data = json.loads(output("claude"))
    data["structured_output"] = json.loads(data["result"])
    data["result"] = "Summary text outside the contract."
    text, metadata = module.parse_completion("claude", json.dumps(data).encode())
    assert json.loads(text) == data["structured_output"] and metadata["model"] == "reported-model"
    data["structured_output"] = {"note": "caf\u00e9 \u2014 corner"}
    assert "caf\u00e9 \u2014 corner" in module.parse_completion("claude", json.dumps(data).encode())[0]
    fenced = json.loads(output("claude"))
    fenced["result"] = "```json\n" + fenced["result"] + "\n```"
    with pytest.raises(ValueError):
        parsed("claude", json.dumps(fenced).encode())


def test_native_schema_is_refused_for_opencode_only():
    assert "--json-schema" in module.invocation("claude", "claude", None, {}, output_schema="{}")
    with pytest.raises(ValueError):
        module.invocation("opencode", "opencode", None, {}, output_schema="{}")


def test_claude_gets_more_structured_output_attempts_and_others_do_not(monkeypatch):
    monkeypatch.setenv("MAX_STRUCTURED_OUTPUT_RETRIES", "1")
    assert module.agent_environment("claude")["MAX_STRUCTURED_OUTPUT_RETRIES"] == "10"
    assert "MAX_STRUCTURED_OUTPUT_RETRIES" not in module.agent_environment("codex")
    assert "MAX_STRUCTURED_OUTPUT_RETRIES" not in module.agent_environment("opencode")


def test_claude_usage_limit_is_named_instead_of_a_generic_process_failure():
    # Shape recorded from Claude Code 2.1.325 on 2026-11-14; fictional session values.
    raw = json.dumps({"type": "result", "subtype": "success", "is_error": True, "terminal_reason": "api_error",
        "api_error": "usage_limit_reached", "result": "You've hit your 5-hour limit"}).encode()
    error = module.reported_failure("claude", raw)
    assert error.code == "usage_limit" and error.payload()["retry"] is True
    assert "5-hour" not in error.message, "Provider text is not echoed"
    assert module.reported_failure("claude", b"not json") is None


@pytest.mark.parametrize("failing", ["--help", "spawn"])
def test_a_call_that_never_started_the_agent_uses_no_allowance(configured, monkeypatch, failing):
    monkeypatch.setenv("MVC_AGENT", "claude")

    async def runner(args, **kwargs):
        if "--help" in args:
            if failing == "--help":
                raise process.CliFailure(b"")
            return help_text()
        if "--version" in args:
            return b"test-agent 1.0"
        raise FileNotFoundError("Fictional missing binary.")
    monkeypatch.setattr(module, "run_cli", runner)
    wrapper = module.CodingAgent()
    with pytest.raises(FlowError) as error:
        ask(wrapper)
    assert error.value.code == "unavailable" and not error.value.charged() and wrapper.calls == 0
