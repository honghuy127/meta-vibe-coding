"""The T040 runner with scripted agents; no inference."""
import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'scripts'))
import handoff_test as handoff  # noqa: E402

PLAN = {'approach': 'Use a shared folder.', 'steps': ['Publish the list to everyone.'], 'data_and_access': [], 'decisions': [],
        'questions_before_starting': [], 'costs_and_risks': [], 'done_when': []}


def error(kind='contradiction', plan_quote='publish the  list to everyone', owner_quote='', consequential=True):
    return {'kind': kind, 'plan_quote': plan_quote, 'owner_quote': owner_quote, 'consequential': consequential, 'why': 'Scripted.'}


def agent(errors, fail=None):
    seen = []

    def caller(role, prompt, schema_model, payload):
        seen.append((role, json.dumps(payload)))
        if role == 'planner':
            return {'role': role, 'result': PLAN}
        if fail and fail(role, payload):
            return {'role': role, 'failure': 'Scripted.'}
        return {'role': role, 'result': {'errors': errors(role, payload), 'readiness': 'can start', 'reason': 'Scripted.'}}
    caller.seen = seen
    return caller


@pytest.fixture
def plan(tmp_path):
    handoff.main(['freeze', '--output', str(tmp_path / 'plan.json')])
    return tmp_path / 'plan.json'


def interface(payload):
    return next(r['interface'] for r in handoff.sessions() if r['owner_said'] == payload['owner_said'])


def test_each_card_has_one_brief_per_interface_and_the_owners_words():
    rows = handoff.sessions()
    assert sorted((r['card'], r['interface']) for r in rows) == [(c, i) for c in 'ABCD' for i in ('chat', 'wrapper')]
    for row in rows:
        assert json.loads(row['brief'])['raw_intent'] == row['owner_said'][0]['owner']
        assert any(s['owner'].startswith('Actually') for s in row['owner_said'])


def test_a_run_uses_24_calls_and_reviewers_see_neither_brief_nor_interface(plan, tmp_path):
    caller = agent(lambda role, payload: [])
    record = handoff.run(plan, tmp_path / 'out.json', caller)
    assert record['calls'] == len(caller.seen) == 24
    for role, payload in caller.seen:
        if role != 'planner':
            assert set(json.loads(payload)) == {'owner_said', 'owner_also_knows', 'plan'}
            assert 'wrapper' not in payload and 'interface' not in payload
    assert record['summary']['recommendation'] == 'chat', 'A tie goes to the simpler workflow'
    with pytest.raises(FileExistsError):
        handoff.run(plan, tmp_path / 'out.json', caller)
    assert len(caller.seen) == 24


def test_the_wrapper_is_kept_only_if_both_reviewers_count_fewer_errors_for_it(plan, tmp_path):
    chat_only = agent(lambda role, p: [error()] if interface(p) == 'chat' else [])
    assert handoff.run(plan, tmp_path / 'a.json', chat_only)['summary']['recommendation'] == 'wrapper'
    split = agent(lambda role, p: [error()] if role == 'claude' and interface(p) == 'chat' else [])
    assert handoff.run(plan, tmp_path / 'b.json', split)['summary']['recommendation'] == 'chat'


def test_only_consequential_errors_with_a_real_quote_count():
    said = [{'owner': 'Members only.'}]
    assert handoff.checked(error(), PLAN, said)
    assert not handoff.checked(error(plan_quote='not in the plan'), PLAN, said)
    assert handoff.checked(error('lost requirement', '', 'members only'), PLAN, said)
    assert not handoff.checked(error('lost requirement', 'Publish the list', ''), PLAN, said)


def test_too_many_failed_reviews_are_inconclusive(plan, tmp_path):
    caller = agent(lambda role, p: [error()] if interface(p) == 'chat' else [],
                   fail=lambda role, p: role == 'codex' and any(w in json.dumps(p) for w in ('running group', 'receipt')))
    result = handoff.run(plan, tmp_path / 'out.json', caller)['summary']
    assert not result['conclusive'] and result['recommendation'] == 'chat' and len(result['codex']['cards']) == 2


def test_a_changed_plan_is_refused_before_any_call(plan, tmp_path):
    plan.write_text(plan.read_text().replace('at most', 'about', 1) if 'at most' in plan.read_text() else '{}')
    caller = agent(lambda role, p: [])
    with pytest.raises(SystemExit):
        handoff.run(plan, tmp_path / 'out.json', caller)
    assert not caller.seen
