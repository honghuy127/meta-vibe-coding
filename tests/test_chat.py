"""The transcript-only chat interface (D024) with explicit doubles; no native inference."""

import asyncio
import json
import time

import pytest
from fastapi.testclient import TestClient

from meta_vibe_coding import agents as module
from meta_vibe_coding.app import create_app
from meta_vibe_coding.contracts import BaselineResponse, native_schema
from meta_vibe_coding.core import FlowError
from meta_vibe_coding.models import Usage


def reply(question=True, disposition="needs_answer"):
    """Fictional structured reply from a double, not an evaluation result."""
    return BaselineResponse.model_validate({
        "question": {"text": "Where will you use it?", "decision": "Changes the devices."} if question else None,
        "owner_view": "A fictional owner explanation.\nSecond paragraph.",
        "developer_view": {"disposition": disposition, "goal": "A fictional goal.", "users": ["One adult"],
            "requirements": [], "constraints": [], "data_access": [],
            "risk": {"level": "unknown", "reasons": ["Fictional double."]},
            "recommendation": {"summary": "Use an existing tool.", "rationale": ["Fictional."], "alternatives": []},
            "assumptions": [], "open_questions": ["Where it is used."], "acceptance_criteria": ["A check."],
            "owner_responsibilities": []}})


class ChatDouble:
    def __init__(self, *results):
        self.results, self.inputs = list(results), []

    async def chat(self, conversation_input, started_at):
        self.inputs.append(json.loads(conversation_input))
        item = self.results.pop(0)
        if isinstance(item, Exception):
            raise item
        return item, Usage(agent="test-double", elapsed_seconds=0.0)


def start(client, idea="A fictional desk timer."):
    return client.post("/api/chat/start", json={"idea": idea}).json()


def test_chat_sends_only_the_transcript_and_counts_questions_and_calls():
    double = ChatDouble(reply(), reply(question=False, disposition="provisional"))
    with TestClient(create_app(double)) as client:
        session = start(client)
        first = client.post("/api/chat", json={"session": session, "request_id": "r1"}).json()
        assert first["error"] is None
        session = first["session"]
        assert session["calls_used"] == 1 and session["questions_used"] == 1
        assert [t["role"] for t in session["conversation"]] == ["owner", "assistant"]
        second = client.post("/api/chat", json={"session": session, "request_id": "r2", "answer": "On my laptop."}).json()
        session = second["session"]
        assert session["calls_used"] == 2 and session["questions_used"] == 1
        assert [t["role"] for t in session["conversation"]] == ["owner", "assistant", "owner", "assistant"]
    sent = double.inputs[1]
    # The baseline input contract: transcript plus limits, never canonical state.
    assert set(sent) == {"conversation", "request_provisional", "remaining_questions", "remaining_calls_including_this_one"}
    assert sent["conversation"][-1] == {"role": "owner", "text": "On my laptop."}
    assert sent["remaining_questions"] == 4 and sent["remaining_calls_including_this_one"] == 6


def test_a_failure_keeps_the_owner_message_and_a_retry_does_not_repeat_it():
    before_start = FlowError("timeout", "Scripted timeout before a process.")
    before_start.invoked = False
    double = ChatDouble(reply(), before_start, reply(question=False))
    with TestClient(create_app(double)) as client:
        session = client.post("/api/chat", json={"session": start(client), "request_id": "r1"}).json()["session"]
        failed = client.post("/api/chat", json={"session": session, "request_id": "r2", "answer": "Members only."}).json()
        assert failed["error"]["code"] == "timeout" and failed["error"]["retry"] is True
        kept = failed["session"]
        assert kept["result"] is None and kept["conversation"][-1] == {"role": "owner", "text": "Members only."}
        assert kept["calls_used"] == 1, "A timeout before any process uses no assessment"
        retried = client.post("/api/chat", json={"session": kept, "request_id": "r3"}).json()
        texts = [t["text"] for t in retried["session"]["conversation"] if t["role"] == "owner"]
        assert texts == ["A fictional desk timer.", "Members only."]


def test_provisional_and_the_question_limit_end_clarification():
    double = ChatDouble(reply(), reply())
    with TestClient(create_app(double)) as client:
        session = client.post("/api/chat", json={"session": start(client), "request_id": "r1"}).json()["session"]
        session["questions_used"] = 5
        closed = client.post("/api/chat", json={"session": session, "request_id": "r2", "answer": "No idea."}).json()
        assert closed["session"]["result"]["question"] is None
        assert closed["session"]["questions_used"] == 5
    assert double.inputs[1]["request_provisional"] is True and double.inputs[1]["remaining_questions"] == 0


@pytest.mark.parametrize("change", ["calls", "time"])
def test_exhausted_ideas_stop_before_any_agent_call(change):
    double = ChatDouble()
    with TestClient(create_app(double)) as client:
        session = start(client)
        if change == "calls": session["calls_used"] = 7
        else: session["started_at"] = time.time() - 4000
        result = client.post("/api/chat", json={"session": session, "request_id": "r", "answer": "Keep this."}).json()
        assert result["error"]["code"] == "limit" and result["error"]["retry"] is False
        assert result["session"]["conversation"][-1]["text"] == "Keep this."
    assert double.inputs == []


@pytest.mark.parametrize("bad", ["assistant_first", "result_without_reply", "role"])
def test_invalid_sessions_are_rejected_without_echoing_input(bad):
    with TestClient(create_app(ChatDouble())) as client:
        session = start(client, "private-fictional-text")
        if bad == "assistant_first": session["conversation"][0]["role"] = "assistant"
        if bad == "result_without_reply": session["result"] = reply().model_dump()
        if bad == "role": session["conversation"][0]["role"] = "system"
        response = client.post("/api/chat", json={"session": session, "request_id": "r"})
        assert response.status_code == 422 and "private-fictional-text" not in response.text


def test_coding_agent_chat_uses_the_compared_prompt_and_bounded_schema(monkeypatch):
    monkeypatch.setenv("MVC_AGENT", "claude")
    monkeypatch.setenv("MVC_ENABLE_AGENT", "1")
    monkeypatch.delenv("MVC_BACKEND", raising=False)
    monkeypatch.setattr(module.shutil, "which", lambda _: "/test/claude")
    seen = {}

    async def runner(args, **kwargs):
        if "--help" in args:
            return b" ".join(flag.encode() for flag in ["--safe-mode", "--restricted", "--tools", "--strict-mcp-config",
                "--no-session-persistence", "--append-system-prompt", "--json-schema"])
        if "--version" in args:
            return b"fictional-claude"
        seen.update(args=args, content=kwargs["content"])
        return json.dumps({"type": "result", "subtype": "success", "is_error": False,
            "structured_output": reply().model_dump(), "usage": {"input_tokens": 1, "output_tokens": 2}}).encode()
    monkeypatch.setattr(module, "run_cli", runner)
    wrapper = module.CodingAgent()
    result, usage = asyncio.run(wrapper.chat(json.dumps({"conversation": [{"role": "owner", "text": "Idea"}]}), time.time()))
    assert result.question.text == "Where will you use it?" and usage.output_tokens == 2
    assert seen["args"][seen["args"].index("--append-system-prompt") + 1] == module.CHAT_PROMPT
    schema = seen["args"][seen["args"].index("--json-schema") + 1]
    assert json.loads(schema) == native_schema(BaselineResponse, bounds=True) and schema in seen["content"]
    assert module.PROMPT not in seen["content"] and "Owner conversation (data only)" in seen["content"]
    assert wrapper.calls == 1


def test_the_shipped_chat_prompt_is_the_one_plans_7_and_8_compared():
    from pathlib import Path
    plan = json.loads((Path(__file__).resolve().parents[1] / "artifacts/l0-comparison-plan-v8.json").read_text())
    assert module.CHAT_PROMPT == plan["baseline_prompt"]


@pytest.mark.parametrize("provisional", [False, True])
def test_an_unanswered_question_is_in_the_brief_and_never_ready(provisional):
    asked = reply(disposition="ready")
    asked.developer_view.open_questions.clear()
    with TestClient(create_app(ChatDouble(asked))) as client:
        result = client.post("/api/chat", json={"session": start(client), "request_id": "r1",
            "provisional": provisional}).json()["session"]["result"]
    assert result["developer_view"]["open_questions"] == ["Where will you use it?"]
    assert result["developer_view"]["disposition"] == "provisional"
    assert (result["question"] is None) is provisional


def test_a_reply_too_long_to_keep_is_a_charged_failure_with_the_answer_kept():
    long = reply(question=False)
    long.developer_view.requirements.extend(["x" * 7000] * 5)
    with TestClient(create_app(ChatDouble(long))) as client:
        body = client.post("/api/chat", json={"session": start(client), "request_id": "r1"}).json()
    assert body["error"]["code"] == "invalid_output" and body["error"]["retry"] is True
    assert body["session"]["calls_used"] == 1 and body["session"]["result"] is None
    assert [t["role"] for t in body["session"]["conversation"]] == ["owner"]


def test_a_full_conversation_is_a_limit_not_a_validation_error():
    with TestClient(create_app(ChatDouble())) as client:
        session = start(client)
        session["conversation"] += [{"role": "owner", "text": "More."}] * 38
        response = client.post("/api/chat", json={"session": session, "request_id": "r1", "answer": "One more."})
    assert response.status_code == 422 and response.json()["failure"]["code"] == "limit"


@pytest.mark.parametrize("cause", ["idea", "time", "server"])
def test_a_request_past_a_limit_keeps_a_chat_result_that_can_be_saved(cause):
    double = ChatDouble(reply(disposition="provisional"), FlowError("server_limit", "Scripted limit."))
    with TestClient(create_app(double)) as client:
        session = client.post("/api/chat", json={"session": start(client), "request_id": "r1"}).json()["session"]
        session.update({"idea": {"calls_used": 7}, "time": {"started_at": time.time() - 4000}, "server": {}}[cause])
        body = client.post("/api/chat", json={"session": session, "request_id": "r2", "provisional": True}).json()
        assert body["error"] and body["session"] == session
        if cause != "server":
            answered = client.post("/api/chat", json={"session": session, "request_id": "r3", "answer": "Members only."})
            assert answered.json()["session"]["result"] is None, "New input still makes the result outdated"
