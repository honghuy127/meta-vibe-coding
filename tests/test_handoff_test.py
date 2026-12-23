"""The handoff runner with scripted agents; no inference."""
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


def agent(errors=lambda role, card: [], readiness=lambda role, card: 'can start', fail=lambda role, card: False):
    seen = []

    def caller(role, prompt, schema_model, payload):
        seen.append((role, json.dumps(payload)))
        if role == 'planner':
            return {'role': role, 'result': PLAN}
        card = next(r['card'] for r in handoff.sessions() if r['owner_said'] == payload['owner_said'])
        if fail(role, card):
            return {'role': role, 'failure': 'Scripted.'}
        return {'role': role, 'result': {'errors': errors(role, card), 'readiness': readiness(role, card), 'reason': 'Scripted.'}}
    caller.seen = seen
    return caller


@pytest.fixture
def plan(tmp_path):
    handoff.main(['freeze', '--output', str(tmp_path / 'plan.json')])
    return tmp_path / 'plan.json'


def test_each_idea_has_its_brief_and_the_owners_words():
    rows = handoff.sessions()
    assert [r['card'] for r in rows] == list('IJKL')
    for row in rows:
        assert json.loads(row['brief'])['raw_intent'] == row['owner_said'][0]['owner']
        assert len(row['owner_said']) >= 3 and 'asked' not in row['owner_said'][-1], 'An idea, an answer and a correction'


def test_a_run_uses_12_calls_and_reviewers_do_not_see_the_brief(plan, tmp_path):
    caller = agent()
    record = handoff.run(plan, tmp_path / 'out.json', caller)
    assert record['calls'] == len(caller.seen) == 12
    for role, payload in caller.seen:
        assert set(json.loads(payload)) == ({'brief'} if role == 'planner' else {'owner_said', 'owner_also_knows', 'plan'})
    assert record['summary']['conclusion'] == 'the brief is enough'
    with pytest.raises(FileExistsError):
        handoff.run(plan, tmp_path / 'out.json', caller)
    assert len(caller.seen) == 12


@pytest.mark.parametrize('caller, conclusion', [
    (agent(lambda role, card: [error()] if role == 'codex' and card in 'IJ' else []), 'improve the brief'),
    (agent(lambda role, card: [error(), error()] if card == 'I' else []), 'the brief is enough'),
    (agent(lambda role, card: [error('unsupported claim'), error(consequential=False)]), 'the brief is enough'),
    (agent(readiness=lambda role, card: 'must ask first' if role == 'claude' and card in 'KL' else 'can start'), 'let the owner settle what is open'),
    (agent(fail=lambda role, card: role == 'codex' and card == 'L'), 'none: a plan or review is missing')])
def test_the_less_favorable_reviewer_decides(plan, tmp_path, caller, conclusion):
    assert handoff.run(plan, tmp_path / 'out.json', caller)['summary']['conclusion'] == conclusion


def test_only_errors_with_a_real_quote_count():
    said = [{'owner': 'Members only.'}]
    assert handoff.checked(error(), PLAN, said)
    assert not handoff.checked(error(plan_quote='not in the plan'), PLAN, said)
    assert handoff.checked(error('lost requirement', '', 'members only'), PLAN, said)
    assert not handoff.checked(error('lost requirement', 'Publish the list', ''), PLAN, said)


def test_a_changed_plan_is_refused_before_any_call(plan, tmp_path):
    plan.write_text('{}')
    caller = agent()
    with pytest.raises(SystemExit):
        handoff.run(plan, tmp_path / 'out.json', caller)
    assert not caller.seen
