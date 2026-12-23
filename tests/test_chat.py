"""The chat and its brief, with explicit doubles; no native inference."""

import asyncio
import json
import re
import time

import pytest
from fastapi.testclient import TestClient

from meta_vibe_coding import agents as module
from meta_vibe_coding.app import create_app
from meta_vibe_coding.contracts import ChatReply, native_schema
from meta_vibe_coding.core import FlowError, check_reply, failure_detail, said_by_owner
from meta_vibe_coding.models import CHAT_TURNS, ChatSession, ChatTurn, Model, Usage


def reply(question=True, disposition="needs_answer", confirmed=()):
    """Fictional structured reply from a double, not an evaluation result."""
    return ChatReply.model_validate({
        "question": {"text": "Where will you use it?", "decision": "Changes the devices."} if question else None,
        "owner_view": "A fictional owner explanation.\nSecond paragraph.",
        "developer_view": {"disposition": disposition, "goal": "A fictional goal.",
            "confirmed": [{"statement": s, "quote": q} for s, q in confirmed], "users": ["One adult"],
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
    # The agent gets the transcript and the limits, nothing else.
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
        assert kept["result"] is None and kept["conversation"][-1] == {"role": "owner", "text": "Members only.", "asked": None}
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


def test_the_agent_gets_the_prompt_as_policy_and_the_schema_with_its_bounds(monkeypatch):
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
    assert seen["args"][seen["args"].index("--append-system-prompt") + 1] == module.PROMPT
    schema = seen["args"][seen["args"].index("--json-schema") + 1]
    assert json.loads(schema) == native_schema(ChatReply, bounds=True) and schema in seen["content"]
    assert module.PROMPT not in seen["content"] and "Owner conversation (data only)" in seen["content"]
    assert wrapper.calls == 1


@pytest.mark.parametrize("listed", [[], ["Where will you use it?"], ["where  will you use it?"]])
@pytest.mark.parametrize("provisional", [False, True])
def test_an_unanswered_question_is_in_the_brief_once_and_never_ready(provisional, listed):
    asked = reply(disposition="ready", confirmed=[("A timer.", "timer")])
    asked.developer_view.open_questions[:] = listed
    with TestClient(create_app(ChatDouble(asked))) as client:
        result = client.post("/api/chat", json={"session": start(client), "request_id": "r1",
            "provisional": provisional}).json()["session"]["result"]
    assert result["developer_view"]["open_questions"] == (listed or ["Where will you use it?"])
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
        session["conversation"] += [{"role": "owner", "text": "More."}] * (CHAT_TURNS - 2)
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


OWNER = ["I coach a running group. We’ll meet weekly.", "Yes", "Actually, only members should see the place.", "I do not know.",
         "I don\u2019t know\u2026", "\u201cI do not know yet?\u201d"]


@pytest.mark.parametrize("quote,found", [
    ("only members should see the place", True), ("ONLY members\nshould  see the place.", True), ("We'll meet weekly", True),
    ("yes", True), ("members should see the meeting place", False), ("run", False), ("eat weekly", False),
    ("a running group. We’ll meet weekly. Yes", False), ("I do not know.", False), (" . ", False),
    ("do not know", False), ("I don\u2019t know\u2026", False), ("\u201cI do not know yet?\u201d", False)])
def test_a_quote_counts_only_as_whole_words_from_one_owner_message(quote, found):
    assert said_by_owner(quote, OWNER) is found


def test_a_confirmed_statement_without_the_owners_words_becomes_an_assumption():
    double = ChatDouble(reply(question=False, disposition="provisional", confirmed=[
        ("It is a desk timer.", "fictional desk timer"), ("It must work offline.", "works offline")]))
    with TestClient(create_app(double)) as client:
        session = client.post("/api/chat", json={"session": start(client), "request_id": "r1"}).json()["session"]
    view = session["result"]["developer_view"]
    assert view["confirmed"] == [{"statement": "It is a desk timer.", "quote": "fictional desk timer"}]
    assert view["assumptions"] == ["It must work offline. (Not confirmed: the app could not find this in your own words.)"]
    # The agent reads the checked version back, not its own claim.
    assert json.loads(session["conversation"][-1]["text"])["developer_view"] == view


def test_the_agents_own_words_do_not_confirm_anything():
    first = reply(disposition="provisional")
    double = ChatDouble(first, reply(question=False, confirmed=[("It is used at a desk.", "Where will you use it")]))
    with TestClient(create_app(double)) as client:
        session = client.post("/api/chat", json={"session": start(client), "request_id": "r1"}).json()["session"]
        body = client.post("/api/chat", json={"session": session, "request_id": "r2", "answer": "Continue."}).json()
    assert body["session"]["result"]["developer_view"]["confirmed"] == []


@pytest.mark.parametrize("confirmed,expected", [([("It is a timer.", "timer")], "ready"), ([], "provisional"),
                                                ([("It is a timer.", "clock")], "provisional")])
def test_a_ready_brief_needs_something_the_owner_confirmed(confirmed, expected):
    checked = check_reply(reply(question=False, disposition="ready", confirmed=confirmed),
                          ChatSession(conversation=[ChatTurn(role="owner", text="A desk timer.")]), False)
    assert checked.developer_view.disposition == expected


@pytest.mark.parametrize("cause,code", [("idea", "limit"), ("time", "limit"), ("server", "server_limit"), (None, "timeout")])
def test_a_failure_offers_retry_only_while_a_call_is_left(cause, code):
    class LastCall(ChatDouble):
        calls_left = 0 if cause == "server" else 3

        async def chat(self, conversation_input, started_at):
            if cause == "time":
                clock["now"] += 4000
            raise FlowError("timeout", "Scripted timeout.")
    clock = {"now": time.time()}
    with pytest.MonkeyPatch.context() as patch, TestClient(create_app(LastCall())) as client:
        patch.setattr("meta_vibe_coding.core.time.time", lambda: clock["now"])
        session = start(client)
        session["calls_used"] = 6 if cause == "idea" else 0
        error = client.post("/api/chat", json={"session": session, "request_id": "r1"}).json()["error"]
    assert error["code"] == code and error["retry"] is (cause is None)
    assert error["message"] == "Scripted timeout.", "What happened is still said"


def test_an_agent_that_may_still_run_is_said_to_also_on_the_last_assessment():
    with TestClient(create_app(ChatDouble(FlowError("still_running", "It may still be running.")))) as client:
        body = {"session": {**start(client), "calls_used": 6}, "request_id": "r1"}
        error = client.post("/api/chat", json=body).json()["error"]
    assert error["code"] == "limit" and error["stopped"] is False and error["message"] == "It may still be running."


def test_refused_requests_say_that_sending_them_again_cannot_help():
    with TestClient(create_app(ChatDouble())) as client:
        assert client.get("/api/config", headers={"Host": "attacker.example"}).status_code == 400
        idea = {"idea": "do-not-echo"}
        cases = [(client.post("/api/chat/start", json=idea, headers={"Origin": "https://other.example"}), 403),
                 (client.post("/api/chat/start", content="do-not-echo", headers={"Content-Type": "text/plain"}), 415),
                 (client.post("/api/chat/start", json={"idea": "do-not-echo " * 12_000}), 413),
                 (client.post("/api/chat/start", json={"idea": 123, "private": "do-not-echo"}), 422)]
        for response, status in cases:
            assert response.status_code == status and "do-not-echo" not in response.text
            assert response.json()["failure"]["retry"] is False and response.json()["error"]


def test_the_page_is_served_at_the_root_and_only_there():
    with TestClient(create_app(ChatDouble())) as client:
        page = client.get("/")
        assert page.headers["cache-control"] == "no-store" and "/app.js" in page.text
        assert client.get("/app.js").status_code == 200
        assert client.get("/chat.html").status_code == 404, "The earlier address is gone"


def test_native_schemas_are_closed_and_keep_local_bounds_separate():
    def check(node):
        assert not set(node).intersection({"title", "default", "minLength", "maxLength", "pattern", "minimum", "maxItems"})
        if node.get("type") == "object":
            assert node["additionalProperties"] is False
            assert set(node["required"]) == set(node["properties"])
        for child in [*node.get("properties", {}).values(), *node.get("$defs", {}).values(), *node.get("anyOf", []),
                      *([node["items"]] if "items" in node else [])]:
            check(child)
    check(native_schema(ChatReply))
    bounded = native_schema(ChatReply, bounds=True)
    assert bounded["$defs"]["Risk"]["properties"]["reasons"]["minItems"] == 1
    assert bounded["$defs"]["Confirmed"]["properties"]["quote"]["minLength"] == 1
    assert json.loads(module.schema_text("claude")) == bounded and "maxLength" not in json.dumps(bounded)
    assert json.loads(module.schema_text("codex")) == json.loads(module.schema_text("opencode")) == native_schema(ChatReply)

    class ArbitraryMap(Model):
        facts: dict[str, str]
    with pytest.raises(ValueError, match="closed objects"):
        native_schema(ArbitraryMap)


def test_operator_failure_detail_names_fields_but_never_values():
    with pytest.raises(ValueError) as error:
        ChatTurn(role="system", text="private-fictional-text")
    assert "role" in failure_detail(error.value) and "private-fictional-text" not in failure_detail(error.value)


@pytest.mark.parametrize("quote,message", [("\u58f2\u4e0a\u3092\u8a08\u7b97", "\u6bce\u6708\u306e\u58f2\u4e0a\u3092\u8a08\u7b97\u3057\u305f\u3044\u3002"),
                                           ("caf\u00e9 list", "A cafe\u0301 list."), ("kh\u00f4ng ai kh\u00e1c", "Ch\u1ec9 t\u00f4i, kh\u00f4ng ai kh\u00e1c.")])
def test_quotes_work_without_spaces_and_with_any_accent_encoding(quote, message):
    assert said_by_owner(quote, [message])


@pytest.mark.parametrize("answer,open_now", [(None, True), ("I do not know.", True), ("On my phone.", False)])
def test_a_question_left_unanswered_stays_open_in_the_next_reply(answer, open_now):
    after = reply(question=False, disposition="ready", confirmed=[("A timer.", "timer")])
    after.developer_view.open_questions.clear()
    with TestClient(create_app(ChatDouble(reply(), after))) as client:
        session = client.post("/api/chat", json={"session": start(client), "request_id": "r1"}).json()["session"]
        view = client.post("/api/chat", json={"session": session, "request_id": "r2", "answer": answer,
            "provisional": answer is None}).json()["session"]["result"]["developer_view"]
    assert view["open_questions"] == (["Where will you use it?"] if open_now else [])
    assert view["disposition"] == ("provisional" if open_now else "ready")


@pytest.mark.parametrize("failure", [FlowError("timeout", "Scripted timeout."), "too long"])
def test_a_charged_failure_without_new_input_keeps_the_result_that_can_be_saved(failure):
    if failure == "too long":
        failure = reply(question=False)
        failure.developer_view.requirements.extend(["x" * 7000] * 5)
    with TestClient(create_app(ChatDouble(reply(disposition="provisional"), failure))) as client:
        session = client.post("/api/chat", json={"session": start(client), "request_id": "r1"}).json()["session"]
        body = client.post("/api/chat", json={"session": session, "request_id": "r2", "provisional": True}).json()
    assert body["error"] and body["session"] == {**session, "calls_used": 2}


@pytest.mark.parametrize("calls_used,server_left,forced,told", [(0, 1, True, 1), (6, None, True, 1), (0, 3, False, 3), (2, 9, False, 5)])
def test_the_last_call_asks_for_a_result_instead_of_a_question(calls_used, server_left, forced, told):
    double = ChatDouble(reply())
    double.calls_left = server_left
    with TestClient(create_app(double)) as client:
        session = {**start(client), "calls_used": calls_used}
        result = client.post("/api/chat", json={"session": session, "request_id": "r1"}).json()["session"]["result"]
    assert double.inputs[0]["request_provisional"] is forced and (result["question"] is None) is forced
    assert double.inputs[0]["remaining_calls_including_this_one"] == told


def test_a_saved_conversation_that_is_not_a_reply_does_not_break_the_request():
    with TestClient(create_app(ChatDouble(reply(question=False)))) as client:
        session = start(client)
        session["conversation"].append({"role": "assistant", "text": "Not JSON."})
        body = client.post("/api/chat", json={"session": session, "request_id": "r1", "answer": "I do not know."})
    assert body.status_code == 200 and body.json()["error"] is None


def test_an_unanswered_question_survives_replies_without_a_question():
    def quiet(disposition):
        silent = reply(question=False, disposition=disposition, confirmed=[("A timer.", "timer")])
        silent.developer_view.open_questions.clear()
        return silent
    double = ChatDouble(reply(), quiet("needs_answer"), quiet("ready"), quiet("ready"), quiet("ready"))
    with TestClient(create_app(double)) as client:
        session = start(client)
        for step in ({}, {"provisional": True}, {"provisional": True}, {"answer": "I do not know."}):
            session = client.post("/api/chat", json={"session": session, "request_id": "r", **step}).json()["session"]
        view = session["result"]["developer_view"]
        assert view["open_questions"] == ["Where will you use it?"] and view["disposition"] == "provisional"
        session = client.post("/api/chat", json={"session": session, "request_id": "r", "answer": "At my desk."}).json()["session"]
    assert session["result"]["developer_view"]["disposition"] == "ready"


def test_answers_to_open_decisions_are_the_owners_words_and_their_questions_are_not():
    after = reply(question=False, disposition="ready", confirmed=[("Helpers take orders.", "Yes, on Mondays"),
                                                                 ("Helpers use the computer.", "helpers use the computer")])
    double = ChatDouble(reply(question=False, disposition="provisional"), after)
    answers = [{"asked": "Do helpers take orders?", "text": "Yes, on Mondays."}, {"asked": "Do helpers use the computer?", "text": "I do not know."}]
    with TestClient(create_app(double)) as client:
        session = client.post("/api/chat", json={"session": start(client), "request_id": "r1"}).json()["session"]
        body = client.post("/api/chat", json={"session": session, "request_id": "r2", "answers": answers, "provisional": True}).json()
    assert double.inputs[1]["conversation"][-2:] == [{"role": "owner", "text": a["text"], "asked": a["asked"]} for a in answers]
    view = body["session"]["result"]["developer_view"]
    assert [item["statement"] for item in view["confirmed"]] == ["Helpers take orders."]
    assert any(text.startswith("Helpers use the computer.") for text in view["assumptions"])
    assert body["session"]["calls_used"] == 2


def test_the_agent_is_told_which_open_decisions_were_left_empty():
    listed = reply(question=False, disposition="provisional")
    listed.developer_view.open_questions[:] = ["Who edits?", "Who pays?", "Allow exports?"]
    double = ChatDouble(listed, FlowError("timeout", "Scripted timeout."), reply(question=False), reply(question=False))
    key = "still_open_unless_these_answers_settle_them"
    with TestClient(create_app(double)) as client:
        session = client.post("/api/chat", json={"session": start(client), "request_id": "r"}).json()["session"]
        answers = [{"asked": "Who edits?", "text": "Me."}, {"asked": "Allow exports?", "text": "I don't know."}]
        for step in ({"answers": answers}, {}, {"answer": "Members only."}):
            session = client.post("/api/chat", json={"session": session, "request_id": "r", **step}).json()["session"]
    assert [sent.get(key) for sent in double.inputs] == [None, ["Who pays?", "Allow exports?"], ["Who pays?", "Allow exports?"], None]


def test_an_answer_to_another_open_decision_does_not_settle_the_page_question():
    def quiet():
        silent = reply(question=False, disposition="ready", confirmed=[("A timer.", "timer")])
        silent.developer_view.open_questions.clear()
        return silent
    with TestClient(create_app(ChatDouble(reply(), quiet(), quiet(), quiet(), quiet()))) as client:
        session = start(client)
        for step, still_open in (({}, True), ({"answer": "I do not know."}, True),
                                 ({"answers": [{"asked": "Who uses it?", "text": "Only me."}]}, True),
                                 ({"answers": [{"asked": "Where will you use it?", "text": "I don't know."}]}, True),
                                 ({"answers": [{"asked": "Where will you use it?", "text": "At my desk."}]}, False)):
            session = client.post("/api/chat", json={"session": session, "request_id": "r", **step}).json()["session"]
            assert ("Where will you use it?" in session["result"]["developer_view"]["open_questions"]) is still_open


def test_a_failure_keeps_answers_to_open_decisions_and_blank_ones_are_refused():
    double = ChatDouble(reply(question=False, disposition="provisional"), FlowError("timeout", "Scripted timeout."), reply(question=False))
    with TestClient(create_app(double)) as client:
        session = client.post("/api/chat", json={"session": start(client), "request_id": "r1"}).json()["session"]
        blank = client.post("/api/chat", json={"session": session, "request_id": "r", "answers": [{"asked": "Who?", "text": " "}]})
        assert blank.status_code == 422 and len(double.inputs) == 1
        kept = client.post("/api/chat", json={"session": session, "request_id": "r2", "answers": [{"asked": "Who?", "text": "Me."}]}).json()["session"]
        assert kept["result"] is None and kept["conversation"][-1] == {"role": "owner", "text": "Me.", "asked": "Who?"}
        assert client.post("/api/chat", json={"session": kept, "request_id": "r3"}).json()["error"] is None
    assert double.inputs[2]["conversation"] == double.inputs[1]["conversation"]


def test_a_question_asked_again_with_other_spacing_is_listed_once():
    again = reply()
    again.question.text = "where  will you use it?"
    again.developer_view.open_questions.clear()
    with TestClient(create_app(ChatDouble(reply(), again))) as client:
        session = client.post("/api/chat", json={"session": start(client), "request_id": "r1"}).json()["session"]
        session = client.post("/api/chat", json={"session": session, "request_id": "r2", "answer": "I do not know."}).json()["session"]
    assert session["result"]["developer_view"]["open_questions"] == ["Where will you use it?"]


def test_a_long_unconfirmed_statement_still_fits_the_reply_schema():
    long = reply(question=False, confirmed=[("x" * 8000, "never said")])
    checked = check_reply(long, ChatSession(conversation=[ChatTurn(role="owner", text="A timer.")]), False)
    ChatReply.model_validate(checked.model_dump())


def test_an_unexpected_field_name_is_not_written_to_the_log():
    data = reply(confirmed=[("A timer.", "timer")]).model_dump()
    data["developer_view"]["confirmed"][0]["private fictional sentence"] = 1
    with pytest.raises(ValueError) as error:
        ChatReply.model_validate(data)
    detail = failure_detail(error.value)
    assert "developer_view.confirmed.0.(unexpected field)" in detail and "private" not in detail


def test_a_page_opened_before_an_update_is_told_to_reload():
    with TestClient(create_app(ChatDouble(reply()))) as client:
        build = re.search("const BUILD = '(\\w{16})'", client.get("/app.js").text)[1]
        origin = {"Origin": "http://testserver"}
        for headers in (origin, {**origin, "X-App-Build": "earlier"}):
            response = client.post("/api/chat/start", json={"idea": "Fictional idea"}, headers=headers)
            assert response.status_code == 409 and "Copy what you still need from this page" in response.json()["error"]
            assert not response.json()["failure"]["ran"]
            assert response.json()["failure"]["retry"] is (headers is origin), "The oldest pages would forget it otherwise"
        assert client.post("/api/chat/start", json={"idea": "Fictional idea"}, headers={**origin, "X-App-Build": build}).status_code == 200
