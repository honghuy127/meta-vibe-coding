"""Deterministic contract checks using explicit test doubles, not product evaluations."""

import asyncio
import json
import time

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from meta_vibe_coding.app import create_app
from meta_vibe_coding.core import FlowError, adopt, export_brief, model_input, prepare, reserve_call
from meta_vibe_coding.models import AdvanceRequest, Candidate, Fact, Question, State, Turn, Usage, normalized_topic


def result(state, *, question=None, facts=None, disposition="ready"):
    """Fictional response from a agent test double, never an evaluation result."""
    facts = facts if facts is not None else {
        "goal": {"value": state.raw_intent, "status": "confirmed", "source_turn_ids": ["t0"]}}
    if question:
        facts = {**facts}
        facts.setdefault(question["topic"], {"value": None, "status": "unknown", "source_turn_ids": []})
    open_questions = []
    if disposition != "ready":
        # A provisional result carries what it leaves unresolved, including owner unknowns.
        keys = [k for k, f in facts.items() if (f.status if hasattr(f, "status") else f["status"]) == "unknown"]
        keys += [k for k in state.owner_unknowns if k not in keys]
        open_questions = [{"topic": key, "text": "Still unresolved.", "blocks_recommendation": False,
            "reason": "Fictional open decision."} for key in keys] or [
            {"topic": "scope", "text": "Scope is still open.", "blocks_recommendation": False, "reason": "Fictional open decision."}]
    candidate = Candidate.model_validate({
        "facts": facts,
        "assessment": {"based_on_revision": state.revision, "disposition": disposition,
            "risk": {"level": "unknown", "reasons": ["A fictional test result, not a risk review."]},
            "hidden_requirements": [],
            "recommendation": {"kind": "local_utility", "summary": "Consider a local utility.",
                "rationale": ["Files stay on the laptop."], "alternatives": ["Existing utility"],
                "owner_responsibilities": ["Preview changes and retain originals."]},
            "acceptance_criteria": ["A dry run shows proposed names."], "open_questions": open_questions,
            "limitations": ["Test-double output."]}, "question": question})
    # This double carries old advice by default, so a test that changes advice does so on purpose.
    previous = state.previous_assessment or state.assessment
    if previous:
        new_questions = candidate.assessment.open_questions
        candidate.assessment = previous.model_copy(deep=True)
        candidate.assessment.based_on_revision = state.revision
        candidate.assessment.disposition = disposition
        topics = {q.topic for q in candidate.assessment.open_questions}
        candidate.assessment.open_questions.extend(
            q for q in new_questions if q.topic not in topics)
    return candidate



def weakened(state, candidate, key=None, **options):
    """An unsupported update keeps the earlier record and is reported to the owner (D022)."""
    updated = adopt(state, candidate, **options)
    assert updated.review.downgrades
    if key:
        assert updated.facts[key] == state.facts[key]
    return updated


def native_result(state, candidate=None):
    """Serialize a scripted response into the native contract, without inference."""
    candidate = candidate or result(state)
    body = candidate.model_dump()
    sources = {"t0": state.raw_intent, **{turn.id: turn.text for turn in state.turns}}
    records = []
    for key, fact in candidate.facts.items():
        if (key in state.facts and key not in candidate.owner_unknowns
                and json.dumps(fact.model_dump(), sort_keys=True)
                == json.dumps(state.facts[key].model_dump(), sort_keys=True)):
            continue
        declaration = candidate.owner_unknowns.get(key)
        # In contract 4, quoted owner words on an unknown fact are the declaration itself.
        evidence = ([declaration.model_dump()] if declaration else [] if fact.status == "unknown" else
            [{"source_turn_id": source, "quote": sources[source][:500]} for source in fact.source_turn_ids])
        records.append({"key": key, "value": fact.value, "status": fact.status, "reason": fact.reason,
            "evidence": evidence})
    return json.dumps({"contract_version": 4, "fact_updates": records,
        "remove_fact_keys": sorted(state.facts.keys() - candidate.facts.keys()),
        "assessment": body["assessment"], "question": body["question"]})


def test_false_unknown_empty_and_strict_types():
    for value, status in [(False, "confirmed"), ([], "confirmed"), (None, "unknown")]:
        fact = Fact(value=value, status=status, source_turn_ids=["t0"])
        assert fact.value == value and type(fact.value) is type(value)
    for data in [{"value": False, "status": "unknown", "source_turn_ids": []},
                 {"value": None, "status": "confirmed", "source_turn_ids": ["t0"]},
                 {"value": "A guess", "status": "assumed", "source_turn_ids": []},
                 {"value": "Fact", "status": "confirmed", "source_turn_ids": []}]:
        with pytest.raises(ValidationError):
            Fact.model_validate(data)
    with pytest.raises(ValidationError):
        State.model_validate({"raw_intent": "Idea", "revision": "1"})


@pytest.mark.parametrize("mutation", ["source", "turn", "version", "revision", "blocking", "goal"])
def test_invalid_state_cannot_be_exported(mutation):
    state = adopt(State(raw_intent="Rename files"), result(State(raw_intent="Rename files")))
    data = state.model_dump()
    if mutation == "source": data["facts"]["goal"]["source_turn_ids"] = ["missing"]
    if mutation == "turn": data["turns"] = [{"id": "t0", "text": "Duplicate"}]
    if mutation == "version": data["schema_version"] = 2
    if mutation == "revision": data["assessment"]["based_on_revision"] -= 1
    if mutation == "blocking": data["assessment"]["open_questions"] = [{"topic": "data", "text": "Private?", "blocks_recommendation": True, "reason": "Changes fit"}]
    if mutation == "goal": data["facts"]["goal"].update(status="assumed", reason="Not confirmed")
    with pytest.raises(ValidationError): State.model_validate(data)


def test_correction_invalidates_export_and_requires_fresh_source():
    original = State(raw_intent="Rename photos by metadata date")
    state = adopt(original, result(original))
    revised = prepare(AdvanceRequest(state=state, request_id="r2", answer="Use filename dates instead."))
    assert revised.raw_intent == original.raw_intent
    assert revised.turns[-1].text == "Use filename dates instead."
    assert revised.assessment is None
    with pytest.raises(FlowError): export_brief(revised)
    bad = result(revised)
    bad.facts["goal"].value = "Rename by filename date"
    weakened(revised, bad, "goal")
    bad.facts["goal"].source_turn_ids = ["t1"]
    updated = adopt(revised, bad)
    assert updated.revision > revised.revision
    assert updated.assessment.based_on_revision == updated.revision
    assert updated.turns[0].text == revised.turns[0].text


@pytest.mark.parametrize("answer", [None, "Coworkers should see only their own loans."])
def test_previous_assessment_is_stale_context_until_successful_adoption(answer):
    base = State(raw_intent="Manage equipment loans.")
    old = result(base, disposition="provisional")
    old.assessment.limitations = ["Revoking future access cannot retrieve existing copies."]
    state = adopt(base, old)
    before = state.model_dump()
    pending = prepare(AdvanceRequest(state=state, request_id="reassess", answer=answer))
    context = json.loads(model_input(pending, True))["state"]
    assert context["assessment"] is None
    assert context["previous_assessment"] == before["assessment"]
    assert pending.previous_assessment.based_on_revision <= pending.revision
    with pytest.raises(FlowError): export_brief(pending)

    # A supplied replacement may revise old advice; the wrapper does not merge it.
    candidate = result(pending, facts=pending.facts, disposition="provisional")
    candidate.assessment.limitations = ["Fresh scripted limitation."]
    updated = adopt(pending, candidate)
    # The owner is shown what went and what came; no accounting is asked of the agent.
    assert updated.review.removed_advice == ["Limit: Revoking future access cannot retrieve existing copies."]
    assert updated.review.added_advice == ["Limit: Fresh scripted limitation."]
    assert "review" not in json.loads(model_input(updated, False))["state"]
    exported = export_brief(updated)
    assert updated.previous_assessment is None
    assert "previous_assessment" not in exported
    assert exported["limitations"] == ["Fresh scripted limitation."]
    assert "existing copies" not in json.dumps(exported)
    pending.previous_assessment.limitations.append("Changed only in the pending copy.")
    assert state.model_dump() == before


@pytest.mark.parametrize("invalid", ["future", "simultaneous"])
def test_previous_assessment_cannot_be_current_or_from_a_future_revision(invalid):
    base = State(raw_intent="Manage equipment loans.")
    state = adopt(base, result(base))
    data = prepare(AdvanceRequest(state=state, request_id="pending")).model_dump()
    if invalid == "future": data["previous_assessment"]["based_on_revision"] = data["revision"] + 1
    else: data["assessment"] = state.assessment.model_dump()
    with pytest.raises(ValidationError, match="pending context"): State.model_validate(data)
    # Older state envelopes have no stale snapshot to migrate.
    del data["previous_assessment"]
    assert State.model_validate(data).previous_assessment is None


def test_previous_advice_does_not_confirm_an_assumed_policy():
    base = State(raw_intent="Manage equipment loans.")
    candidate = result(base, disposition="provisional")
    candidate.facts["loan.approval"] = Fact(value=True, status="assumed", source_turn_ids=[],
        reason="A proposed workflow, not an owner decision.")
    candidate.assessment.acceptance_criteria = ["Proposed: an extension needs owner approval."]
    state = adopt(base, candidate)
    pending = prepare(AdvanceRequest(state=state, request_id="continue", answer="Continue."))
    assert pending.previous_assessment.acceptance_criteria == candidate.assessment.acceptance_criteria
    confirmation = result(pending, facts={**pending.facts, "loan.approval": Fact(
        value=True, status="confirmed", source_turn_ids=["t0"])})
    confirmation.assessment.disposition = "provisional"
    weakened(pending, confirmation, "loan.approval")


def test_http_failures_retain_one_snapshot_through_retry_and_later_correction():
    base = State(raw_intent="Manage equipment loans.")
    original = adopt(base, result(base, disposition="provisional"))
    snapshot = original.assessment.model_dump()

    class ReassessingAgent(FakeAgent):
        calls = 0
        async def assess(self, state, provisional):
            self.calls += 1
            assert state.assessment is None
            assert json.loads(model_input(state, provisional))["state"]["previous_assessment"] == snapshot
            if self.calls == 1: raise FlowError("timeout", "Scripted timeout, no native call.")
            if self.calls == 2:
                return result(state, facts=state.facts, question={"topic": "loan.approval",
                    "text": "Who approves requests?", "decision": "Changes the proposed workflow."}), Usage(
                        agent="test-double", elapsed_seconds=0.0)
            return result(state, facts=state.facts), Usage(agent="test-double", elapsed_seconds=0.0)

    with TestClient(create_app(ReassessingAgent())) as client:
        state = original.model_dump()
        for index, answer in enumerate(["Only coworkers' own loans.", None, "No extension requests needed."]):
            response = client.post('/api/advance', json={"state": state,
                "request_id": f"snapshot-{index}", "answer": answer}).json()
            state = response["state"]
            if index < 2:
                assert response["error"]["code"] == ("timeout" if index == 0 else "invalid_output")
                assert state["assessment"] is None and state["previous_assessment"] == snapshot
                assert client.post('/api/export', json=state).status_code == 409
            else:
                assert response["error"] is None and state["previous_assessment"] is None
                assert client.post('/api/export', json=state).status_code == 200
        assert [turn["id"] for turn in state["turns"]] == ["t1", "t2"]
        assert state["agent_calls"] == 3


def test_cannot_drop_confirmed_fact_or_adopt_stale_assessment():
    base = State(raw_intent="Rename files")
    state = adopt(base, result(base))
    with pytest.raises(FlowError): adopt(state, result(state, facts={}))
    with pytest.raises(FlowError): adopt(state, result(base))


def test_unknown_answer_and_question_retirement():
    state = State(raw_intent="Inventory photos")
    question = {"topic": "data.sensitive", "text": "Do photos contain private details?", "decision": "Changes storage requirements"}
    state = adopt(state, result(state, question=question, disposition="provisional"))
    state = prepare(AdvanceRequest(state=state, request_id="r2", question_id="q1", answer="I don't know."))
    facts = {**state.facts, "data.sensitive": Fact(value=None, status="unknown", source_turn_ids=["t1"])}
    updated = adopt(state, result(state, facts=facts, disposition="provisional"))
    assert updated.facts["data.sensitive"].value is None
    assert updated.questions[0].answer_turn_id == "t1"
    again = adopt(updated, result(updated, question=question, disposition="provisional"))
    assert len(again.questions) == 1 and again.review.downgrades
    pending = adopt(State(raw_intent="Files"), result(State(raw_intent="Files"), question=question, disposition="provisional"))
    final = adopt(pending, result(pending))
    assert final.questions[0].retired


def test_export_only_referenced_sources():
    state = State(raw_intent="Rename files", turns=[Turn(id="t1", text="Unreferenced private note")])
    state = adopt(state, result(state, disposition="provisional"))
    brief = export_brief(state)
    assert brief["disposition"] == "provisional"
    assert brief["sources"] == [{"id": "t0", "text": "Rename files"}]
    assert "Unreferenced private note" not in json.dumps(brief)
    assert "turns" not in brief and "agent_calls" not in brief


@pytest.mark.parametrize("state", [State(raw_intent="x", agent_calls=7), State(raw_intent="x", started_at=time.time()-1801)])
def test_session_limits(state):
    with pytest.raises(FlowError): reserve_call(state)


class FakeAgent:
    model = "explicit-test-double"
    def __init__(self, failure=False): self.failure = failure
    async def assess(self, state, provisional):
        if self.failure: raise FlowError("timeout", "Test timeout")
        return result(state), Usage(agent="test-double", model=self.model, elapsed_seconds=0.0)


def test_http_flow_and_failure_preserve_reply():
    for failure in [False, True]:
        with TestClient(create_app(FakeAgent(failure))) as client:
            state = client.post('/api/start', json={"idea": "Rename files"}).json()
            response = client.post('/api/advance', json={"state": state, "request_id": "r1", "answer": "Keep originals"}).json()
            assert response["request_id"] == "r1"
            assert response["state"]["turns"][0]["text"] == "Keep originals"
            assert response["state"]["agent_calls"] == 1
            if failure:
                assert response["error"]["code"] == "timeout"
                assert response["state"]["assessment"] is None
                assert client.post('/api/export', json=response["state"]).status_code == 409
            else:
                assert response["error"] is None
                assert client.post('/api/export', json=response["state"]).status_code == 200


@pytest.mark.parametrize("previous_questions", [0, 5])
def test_provisional_request_does_not_add_another_question(previous_questions):
    class QuestioningAgent(FakeAgent):
        calls = 0
        async def assess(self, state, provisional):
            self.calls += 1
            assert provisional
            candidate = result(state, facts={key: fact.model_dump() for key, fact in state.facts.items()},
                disposition="provisional", question={"topic": "operations.budget", "text": "What is the budget?",
                    "decision": "Changes available options."})
            body = candidate.model_dump()
            body["assessment"]["open_questions"] = [{"topic": "operations.budget", "text": "Budget is unknown.",
                "blocks_recommendation": False, "reason": "Check costs before choosing."}]
            return Candidate.model_validate(body), Usage(agent="test-double", elapsed_seconds=0.0)
    state = State(raw_intent="Fictional idea", facts={
        "goal": Fact(value="Fictional idea", status="confirmed", source_turn_ids=["t0"]),
        "operations.budget": Fact(value=None, status="unknown", source_turn_ids=[])},
        questions=[Question(id=f"q{i+1}", topic=f"topic{i}", text="Earlier question?",
            decision="Changed an earlier decision.") for i in range(previous_questions)])
    agent = QuestioningAgent()
    with TestClient(create_app(agent)) as client:
        response = client.post('/api/advance', json={"state": state.model_dump(),
            "request_id": "provisional", "provisional": True}).json()
        assert response["error"] is None
        updated = response["state"]
        assert len(updated["questions"]) == previous_questions
        assert all(question["retired"] for question in updated["questions"])
        assert updated["facts"]["operations.budget"]["status"] == "unknown"
        assert updated["assessment"]["open_questions"][0]["topic"] == "operations.budget"
        assert updated["turns"] == [] and agent.calls == 1
        assert client.post('/api/export', json=updated).status_code == 200


def test_ending_clarification_does_not_allow_dropping_confirmed_facts():
    base = State(raw_intent="Fictional idea")
    state = adopt(base, result(base))
    with pytest.raises(FlowError):
        adopt(state, result(state, facts={}, disposition="provisional"), allow_question=False)


def test_http_origin_host_and_invalid_state_do_not_echo_input():
    with TestClient(create_app(FakeAgent())) as client:
        assert client.post('/api/start', json={"idea": "private"}, headers={"Origin": "https://other.example"}).status_code == 403
        assert client.get('/api/config', headers={"Host": "attacker.example"}).status_code == 400
        response = client.post('/api/start', json={"idea": 123, "private": "do-not-echo"})
        assert response.status_code == 422
        assert "do-not-echo" not in response.text
        assert client.get('/').headers['cache-control'] == 'no-store'
        assert client.get('/app.js').status_code == 200


def test_bare_continue_does_not_confirm_assumptions():
    state = State(raw_intent="A tool", facts={"goal": Fact(value="Organize records", status="assumed", source_turn_ids=["t0"], reason="Inferred")})
    state = prepare(AdvanceRequest(state=state, request_id="next", answer="Continue."))
    candidate = result(state, disposition="provisional")
    candidate.facts["goal"] = Fact(value="Organize records", status="confirmed", source_turn_ids=["t1"])
    weakened(state, candidate, "goal")


@pytest.mark.parametrize("allow_question", [True, False])
def test_ready_with_another_question_is_rejected(allow_question):
    state = State(raw_intent="A tool")
    question = {"topic": "usage", "text": "Who uses it?", "decision": "Changes access"}
    with pytest.raises(FlowError): adopt(state, result(state, question=question), allow_question=allow_question)


def test_reassessment_cannot_rewrite_confirmed_fact_without_new_owner_input():
    base = State(raw_intent="Keep files local")
    state = adopt(base, result(base))
    candidate = result(state)
    candidate.facts["goal"].value = "Upload files to a server"
    weakened(state, candidate, "goal")


@pytest.mark.parametrize("before,after", [(False, 0), ([False], [0]), (1, 1.0)])
def test_fact_type_change_requires_evidence_and_advances_revision(before, after):
    base = State(raw_intent="Keep records local")
    candidate = result(base)
    candidate.facts["data.example"] = Fact(value=before, status="confirmed", source_turn_ids=["t0"])
    state = adopt(base, candidate)
    changed = result(state, facts={**state.facts, "data.example": Fact(value=after, status="confirmed", source_turn_ids=["t0"])})
    weakened(state, changed, "data.example")
    revised = prepare(AdvanceRequest(state=state, request_id="type-change", answer="Use the revised value."))
    changed.assessment.based_on_revision = revised.revision
    changed.facts["data.example"].source_turn_ids = ["t1"]
    updated = adopt(revised, changed)
    assert updated.revision == revised.revision + 1
    assert type(updated.facts["data.example"].value) is type(after)


def test_question_can_reopen_only_with_new_owner_conflict_source():
    state = State(raw_intent="Publish event information")
    question = {"topic": "access.public", "text": "Who can see it?", "decision": "Changes sharing"}
    state = adopt(state, result(state, question=question, disposition="provisional"))
    state = prepare(AdvanceRequest(state=state, request_id="answer", question_id="q1", answer="Everyone can see it."))
    state = adopt(state, result(state, disposition="provisional"))
    repeated = {**question, "conflict_turn_id": "t1"}
    assert len(weakened(state, result(state, question=repeated, disposition="provisional")).questions) == 1
    state = prepare(AdvanceRequest(state=state, request_id="correction", answer="Only part should be public; the linked content may be private."))
    repeated["conflict_turn_id"] = "t2"
    repeated["decision"] = "Your new mixed-access request conflicts with public-only sharing; clarify which content is private."
    updated = adopt(state, result(state, question=repeated, disposition="provisional"))
    assert updated.questions[-1].conflict_turn_id == "t2"
    assert updated.questions[-1].answer_turn_id is None
    refused = weakened(state, result(state, question={**repeated, "conflict_turn_id": "missing"}, disposition="provisional"))
    assert len(refused.questions) == 1 and "Who can see it?" in refused.review.downgrades[0]


@pytest.mark.parametrize("sources", [[], ["t0"]])
def test_retry_cannot_confirm_an_assumption_without_new_owner_input(sources):
    base = State(raw_intent="A tool for events")
    assumed = Fact(value="Organize events", status="assumed", source_turn_ids=sources, reason="Inferred goal")
    state = adopt(base, result(base, facts={"goal": assumed}, disposition="provisional"))
    retry = prepare(AdvanceRequest(state=state, request_id="retry"))
    confirmation = Fact(value="Organize events", status="confirmed", source_turn_ids=["t0"])
    weakened(retry, result(retry, facts={"goal": confirmation}, disposition="provisional"), "goal")
    answered = prepare(AdvanceRequest(state=state, request_id="answer", answer="Yes, I want to organize events."))
    # A failed request has no adopted assessment yet: retry may use the retained new reply.
    retry = prepare(AdvanceRequest(state=answered, request_id="retry-retained-reply"))
    confirmation.source_turn_ids = ["t1"]
    updated = adopt(retry, result(retry, facts={"goal": confirmation}))
    assert updated.assessed_turn_count == 1
    assert "assessed_turn_count" not in export_brief(updated)


def test_already_assessed_reply_cannot_reconfirm_or_rewrite_facts_on_retry():
    base = State(raw_intent="Organize events")
    state = prepare(AdvanceRequest(state=base, request_id="reply", answer="Use it on my phone."))
    assumed = Fact(value="One organizer", status="assumed", source_turn_ids=[], reason="Inferred usage")
    candidate = result(state)
    candidate.facts["users.primary"] = assumed
    state = adopt(state, candidate)
    retry = prepare(AdvanceRequest(state=state, request_id="retry"))
    candidate = result(retry, facts={**state.facts, "users.primary": Fact(value="One organizer", status="confirmed", source_turn_ids=["t1"])})
    weakened(retry, candidate, "users.primary")
    candidate = result(retry, facts=state.facts.copy())
    candidate.facts["goal"] = Fact(value="Build a mobile app", status="confirmed", source_turn_ids=["t1"])
    weakened(retry, candidate, "goal")


def test_retired_question_cannot_receive_a_late_answer():
    base = State(raw_intent="Organize events")
    question = {"topic": "usage", "text": "Who uses it?", "decision": "Changes access"}
    state = adopt(base, result(base, question=question, disposition="provisional"))
    state = adopt(state, result(state))
    assert state.questions[0].retired
    with pytest.raises(FlowError):
        prepare(AdvanceRequest(state=state, request_id="late", question_id="q1", answer="Three people"))


def test_valid_nonsequential_ids_do_not_collide_with_new_records():
    state = State(raw_intent="Organize events", turns=[Turn(id="t2", text="Phone access matters.")],
        questions=[Question(id="q2", topic="older", text="An older question?", decision="Changes access", retired=True)])
    state = prepare(AdvanceRequest(state=state, request_id="reply", answer="Only club members."))
    assert state.turns[-1].id == "t3"
    question = {"topic": "updates", "text": "How often are events updated?", "decision": "Changes owner workload"}
    state = adopt(state, result(state, question=question, disposition="provisional"))
    assert state.questions[-1].id == "q3"


@pytest.mark.parametrize("value", [False, 0, [], "", " "])
@pytest.mark.parametrize("disposition", ["ready", "provisional"])
def test_result_requires_a_textual_nonempty_goal(value, disposition):
    state = State(raw_intent="Organize events")
    candidate = result(state, disposition=disposition)
    candidate.facts["goal"] = Fact(value=value, status="confirmed", source_turn_ids=["t0"])
    with pytest.raises(FlowError): adopt(state, candidate)


def test_assessed_reply_count_cannot_claim_future_or_unreviewed_input():
    with pytest.raises(ValidationError): State(raw_intent="Idea", assessed_turn_count=1)
    state = adopt(State(raw_intent="Idea"), result(State(raw_intent="Idea")))
    payload = state.model_dump()
    payload["turns"] = [{"id": "t1", "text": "New reply without reassessment"}]
    with pytest.raises(ValidationError): State.model_validate(payload)


def test_an_empty_provisional_result_is_kept_but_cannot_be_saved():
    from meta_vibe_coding.core import export_brief, prepare
    from meta_vibe_coding.models import AdvanceRequest
    state = State(raw_intent="Fictional idea")
    fuller = adopt(state, result(state, disposition="provisional"))
    assert export_brief(fuller)["open_questions"]
    pending = prepare(AdvanceRequest(state=fuller, request_id="r1", answer="More detail."))
    empty = result(pending, disposition="provisional").model_dump()
    empty["assessment"].update(acceptance_criteria=[], open_questions=[], limitations=[])
    adopted = adopt(pending, Candidate.model_validate(empty))
    assert adopted.assessment.disposition == "needs_answer"
    assert any("listed no open decisions and limitations" in note for note in adopted.review.downgrades)
    assert adopted.review.removed_advice, "The owner sees what the emptier result dropped"
    with pytest.raises(FlowError):
        export_brief(adopted)
    # The state rule itself is unchanged: a provisional result without them is never valid.
    payload = adopted.model_dump()
    payload["assessment"]["disposition"] = "provisional"
    with pytest.raises(ValidationError, match="open questions and limitations"):
        State.model_validate(payload)


@pytest.mark.parametrize("missing", ["open_questions", "limitations"])
def test_a_provisional_result_missing_either_part_is_marked_not_ready_to_save(missing):
    state = State(raw_intent="Fictional idea")
    body = result(state, disposition="provisional").model_dump()
    body["assessment"][missing] = []
    adopted = adopt(state, Candidate.model_validate(body))
    assert adopted.assessment.disposition == "needs_answer"
    part = "open decisions" if missing == "open_questions" else "limitations"
    assert [n for n in adopted.review.downgrades if f"listed no {part}," in n]


def test_a_provisional_result_must_keep_each_owner_unknown_open():
    state = State(raw_intent="A tool. I don't know the budget.", facts={
        "goal": {"value": "A tool.", "status": "confirmed", "source_turn_ids": ["t0"]},
        "operations.budget": {"value": None, "status": "unknown", "source_turn_ids": ["t0"]}},
        owner_unknowns={"operations.budget": {"source_turn_id": "t0", "quote": "I don't know the budget."}})
    body = result(state, facts=state.facts, disposition="provisional").model_dump()
    assert {q["topic"] for q in body["assessment"]["open_questions"]} == {"operations.budget"}
    adopt(state, Candidate.model_validate(body))
    body["assessment"]["open_questions"] = [{"topic": "scope", "text": "Scope is open.", "blocks_recommendation": False, "reason": "Fictional."}]
    adopted = adopt(state, Candidate.model_validate(body))
    added = [q for q in adopted.assessment.open_questions if q.topic == "operations.budget"]
    assert added and "I don't know the budget." in added[0].text and not added[0].blocks_recommendation
    assert adopted.assessment.disposition == "provisional"
    assert any("Added “operations.budget” to the open decisions" in n for n in adopted.review.downgrades)
    # The state rule itself still holds for anything that reaches validation.
    payload = adopted.model_dump()
    payload["assessment"]["open_questions"] = payload["assessment"]["open_questions"][:1]
    with pytest.raises(ValidationError, match="owner does not know"):
        State.model_validate(payload)


def test_an_owner_unknown_is_added_even_when_the_agent_lists_nothing():
    state = State(raw_intent="A tool. I don't know the budget.", facts={
        "goal": {"value": "A tool.", "status": "confirmed", "source_turn_ids": ["t0"]},
        "operations.budget": {"value": None, "status": "unknown", "source_turn_ids": ["t0"]}},
        owner_unknowns={"operations.budget": {"source_turn_id": "t0", "quote": "I don't know the budget."}})
    body = result(state, facts=state.facts, disposition="provisional").model_dump()
    body["assessment"].update(open_questions=[], limitations=[])
    adopted = adopt(state, Candidate.model_validate(body))
    assert [q.topic for q in adopted.assessment.open_questions] == ["operations.budget"]
    assert adopted.assessment.disposition == "needs_answer", "Still no limitations, so D026 applies"


def test_an_added_unknown_from_the_button_names_the_question_it_answered():
    from meta_vibe_coding.core import prepare
    from meta_vibe_coding.models import AdvanceRequest
    state = State(raw_intent="Fictional idea")
    asked = adopt(state, result(state, disposition="needs_answer", question={
        "topic": "access.visibility", "text": "Who should see the list?", "decision": "Changes sharing."}))
    question = asked.questions[-1]
    pending = prepare(AdvanceRequest(state=asked, request_id="r1", answer="I don't know.",
                                     question_id=question.id, declares_unknown=True))
    body = result(pending, facts={k: v.model_dump() for k, v in pending.facts.items()}, disposition="provisional").model_dump()
    body["assessment"]["open_questions"] = [{"topic": "scope", "text": "Scope is open.", "blocks_recommendation": False,
                                             "reason": "Fictional."}]
    adopted = adopt(pending, Candidate.model_validate(body))
    added = [q.text for q in adopted.assessment.open_questions if q.topic == "access.visibility"]
    assert added == ["Who should see the list? You said: “I don't know.”"]


def test_ready_results_are_not_held_to_the_provisional_rule():
    state = State(raw_intent="Fictional idea")
    body = result(state, disposition="ready").model_dump()
    body["assessment"].update(open_questions=[], limitations=[])
    assert adopt(state, Candidate.model_validate(body)).assessment.disposition == "ready"


def test_an_owner_unknown_topic_matches_whatever_its_case_or_spacing():
    state = State(raw_intent="A tool. I don't know the budget.", facts={
        "goal": {"value": "A tool.", "status": "confirmed", "source_turn_ids": ["t0"]},
        "operations.budget": {"value": None, "status": "unknown", "source_turn_ids": ["t0"]}},
        owner_unknowns={"operations.budget": {"source_turn_id": "t0", "quote": "I don't know the budget."}})
    body = result(state, facts=state.facts, disposition="provisional").model_dump()
    body["assessment"]["open_questions"][0]["topic"] = "  Operations.Budget "
    adopt(state, Candidate.model_validate(body))


def test_a_refusal_before_any_agent_process_does_not_use_an_assessment():
    class Refusing(FakeAgent):
        def __init__(self, code): self.code = code
        async def assess(self, state, provisional):
            raise FlowError(self.code, "Scripted refusal, no agent process.")
    for code, charged in [("busy", False), ("disabled", False), ("server_limit", False), ("timeout", True)]:
        with TestClient(create_app(Refusing(code))) as client:
            state = client.post('/api/start', json={"idea": "A fictional desk timer."}).json()
            response = client.post('/api/advance', json={"state": state, "request_id": "r"}).json()
            assert response["state"]["agent_calls"] == (1 if charged else 0), code
            assert response["error"]["next_action"] and response["error"]["retry"] is (code in {"busy", "timeout"})
    explicit = FlowError("timeout", "Stopped before the process started.")
    explicit.invoked = False
    assert not explicit.charged()


def test_review_reports_changed_scalars_and_stays_out_of_the_export():
    base = State(raw_intent="Fictional idea")
    state = adopt(base, result(base, disposition="provisional"))
    assert state.review.removed_advice == state.review.added_advice == []
    candidate = result(state, facts=state.facts, disposition="provisional")
    candidate.assessment.risk.level = "high"
    candidate.assessment.recommendation.kind = "do_not_build"
    updated = adopt(state, candidate)
    assert "Risk level: unknown" in updated.review.removed_advice
    assert "Risk level: high" in updated.review.added_advice
    assert any(line.startswith("Recommendation (do not build)") for line in updated.review.added_advice)
    assert "review" not in export_brief(updated)
    assert prepare(AdvanceRequest(state=updated, request_id="next")).review is None


GOAL = {"value": "Fictional idea", "status": "confirmed", "source_turn_ids": ["t0"]}


def readers(value, sources):
    return {"value": value, "status": "confirmed", "source_turn_ids": sources}


def kept_notes(state):
    return [n for n in state.review.downgrades if n.startswith("Kept the earlier record")]


def test_an_uncited_change_after_a_new_reply_keeps_the_fact_and_opens_the_conflict():
    from meta_vibe_coding.core import export_brief, prepare
    from meta_vibe_coding.models import AdvanceRequest
    state = State(raw_intent="Fictional idea")
    first = adopt(state, result(state, facts={"goal": GOAL, "audience.readers": readers("Anyone online", ["t0"])},
                                disposition="provisional"))
    pending = prepare(AdvanceRequest(state=first, request_id="r2", answer="Actually only members should see the comments."))
    body = result(pending, facts={"goal": GOAL, "audience.readers": readers("Members only", ["t0"])},
                  disposition="provisional")
    adopted = adopt(pending, body)
    assert adopted.facts["audience.readers"].value == "Anyone online", "The owner's confirmation stays"
    assert kept_notes(adopted) == ["Kept the earlier record for “audience.readers”: the agent changed something you "
                                   "confirmed but did not link the change to your latest reply."]
    conflict = [q for q in adopted.assessment.open_questions if q.topic == "audience.readers"]
    assert len(conflict) == 1 and not conflict[0].blocks_recommendation
    assert "“Anyone online”" in conflict[0].text and "agent proposed “Members only”" in conflict[0].text
    assert any(q["topic"] == "audience.readers" for q in export_brief(adopted)["open_questions"]), "The brief carries it"


def test_a_conflict_the_agent_already_lists_is_not_added_twice():
    from meta_vibe_coding.core import prepare
    from meta_vibe_coding.models import AdvanceRequest
    state = State(raw_intent="Fictional idea")
    first = adopt(state, result(state, facts={"goal": GOAL, "audience.readers": readers("Anyone online", ["t0"])},
                                disposition="provisional"))
    pending = prepare(AdvanceRequest(state=first, request_id="r2", answer="Actually only members should see the comments."))
    body = result(pending, facts={"goal": GOAL, "audience.readers": readers("Members only", ["t0"])},
                  disposition="provisional").model_dump()
    body["assessment"]["open_questions"].append({"topic": "Audience.Readers", "text": "Who reads it?",
                                                 "blocks_recommendation": False, "reason": "Fictional."})
    adopted = adopt(pending, Candidate.model_validate(body))
    assert [q.text for q in adopted.assessment.open_questions if normalized_topic(q.topic) == "audience.readers"] == ["Who reads it?"]


def test_a_change_to_a_confirmed_fact_without_any_new_reply_says_so_and_opens_nothing():
    state = State(raw_intent="Fictional idea")
    first = adopt(state, result(state, facts={"goal": GOAL, "audience.readers": readers("Anyone online", ["t0"])},
                                disposition="provisional"))
    adopted = adopt(first, result(first, facts={"goal": GOAL, "audience.readers": readers("Members only", ["t0"])},
                                  disposition="provisional"))
    assert kept_notes(adopted) == ["Kept the earlier record for “audience.readers”: it changed something you "
                                   "confirmed, and you have not replied since."]
    assert not [q for q in adopted.assessment.open_questions if q.topic == "audience.readers"]


def test_a_change_to_a_fact_the_latest_reply_already_confirmed_says_so():
    from meta_vibe_coding.models import Turn
    state = State(raw_intent="Fictional idea", turns=[Turn(id="t1", text="Anyone online can read it.")],
                  facts={"goal": GOAL, "audience.readers": readers("Anyone online", ["t1"])})
    adopted = adopt(state, result(state, facts={"goal": GOAL, "audience.readers": readers("Members only", ["t1"])},
                                  disposition="provisional"))
    assert kept_notes(adopted) == ["Kept the earlier record for “audience.readers”: it changed something your latest "
                                   "reply already confirmed, with nothing newer from you."]


def test_a_request_past_a_limit_keeps_a_result_that_can_be_saved():
    base = State(raw_intent="Fictional idea")
    state = adopt(base, result(base, disposition="provisional")).model_copy(update={"agent_calls": 7})
    with TestClient(create_app(FakeAgent())) as client:
        body = client.post('/api/advance', json={"state": state.model_dump(), "request_id": "r", "provisional": True}).json()
        assert body["error"]["code"] == "limit" and body["state"] == state.model_dump()
        assert client.post('/api/export', json=body["state"]).status_code == 200
        body = client.post('/api/advance', json={"state": state.model_dump(), "request_id": "r", "answer": "Members only."}).json()
        assert body["state"]["assessment"] is None, "New input still makes the result outdated"
