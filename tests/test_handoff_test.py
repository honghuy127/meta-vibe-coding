"""The handoff runner with scripted sessions and agents; no inference."""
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


def agent(readiness=lambda role, card, later: 'can start', errors=lambda role, card, later: [], fail=lambda role, card, later: False):
    seen = []

    def caller(role, prompt, schema_model, payload):
        seen.append((role, payload))
        if role == 'planner':
            return {'role': role, 'result': PLAN}
        where = role, payload['owner_said'][0]['owner'][-1], len(payload['owner_said']) == 2
        if fail(*where):
            return {'role': role, 'failure': 'Scripted.'}
        return {'role': role, 'result': {'errors': errors(*where), 'readiness': readiness(*where), 'reason': 'Scripted.'}}
    caller.seen = seen
    return caller


@pytest.fixture
def plan(tmp_path):
    handoff.main(['freeze', '--output', str(tmp_path / 'plan.json')])
    return tmp_path / 'plan.json'


@pytest.fixture
def files(tmp_path):
    def write(silent='', **change):
        paths = []
        for card in handoff.sim.CARDS:
            idea = {'question_shown': None, 'text': f'Idea {card}'}
            answer = {'question_shown': {'text': 'Who sees it?'}, 'text': 'Members only.'}
            step = {'brief_before': json.dumps({'owner_messages': [idea]}), 'answers': [], 'brief_after': None}
            if card not in silent:
                step.update(answers=[{'number': 1, 'text': 'Members only.'}], brief_after=json.dumps({'owner_messages': [idea, answer]}))
            paths.append(tmp_path / f'{card}.json')
            paths[-1].write_text(json.dumps({'settle': True, 'input_hashes': handoff.sim.input_hashes(), 'finished_at_utc': 'now',
                                             'participants': [{'conditions': [{'card': card, 'settle': step}]}], **change}))
        return paths
    return write


def test_both_briefs_of_every_idea_are_planned_and_reviewed_blind(plan, files, tmp_path):
    caller = agent()
    record = handoff.run(plan, files(), tmp_path / 'out.json', caller)
    assert record['calls'] == len(caller.seen) == 24
    for role, payload in caller.seen:
        assert set(payload) == ({'brief'} if role == 'planner' else {'owner_said', 'owner_also_knows', 'plan'})
    assert record['rows'][0]['after']['owner_said'][1] == {'question_on_page': 'Who sees it?', 'owner': 'Members only.'}
    with pytest.raises(FileExistsError):
        handoff.run(plan, files(), tmp_path / 'out.json', caller)
    assert len(caller.seen) == 24


def asks(role, card, later):
    return 'must ask first' if role == 'codex' and card in 'MN' and not later else 'can start'


@pytest.mark.parametrize('caller, silent, conclusion', [
    (agent(asks), '', 'keep the step'),
    (agent(asks), 'M', 'take the step out'),
    (agent(), '', 'take the step out'),
    (agent(asks, lambda role, card, later: [error()] if role == 'claude' and card == 'P' and later else []), '', 'take the step out'),
    (agent(asks, lambda role, card, later: [error('unsupported claim'), error(consequential=False)] if later else []), '', 'keep the step'),
    (agent(asks, fail=lambda role, card, later: role == 'claude' and card == 'P'), '', 'none: a brief, plan or review is missing'),
    (agent(asks), 'MNOP', 'none: a brief, plan or review is missing')])
def test_the_rule_decides(plan, files, tmp_path, caller, silent, conclusion):
    assert handoff.run(plan, files(silent), tmp_path / 'out.json', caller)['summary']['conclusion'] == conclusion


def test_only_errors_with_a_real_quote_count():
    said = [{'owner': 'Members only.'}]
    assert handoff.checked(error(), PLAN, said)
    assert not handoff.checked(error(plan_quote='not in the plan'), PLAN, said)
    assert handoff.checked(error('lost requirement', '', 'members only'), PLAN, said)
    assert not handoff.checked(error('lost requirement', 'Publish the list', ''), PLAN, said)


@pytest.mark.parametrize('change', [{'input_hashes': {}}, {'settle': False}, 'plan', 'missing card'])
def test_other_inputs_than_the_frozen_ones_are_refused_before_any_call(plan, files, tmp_path, change):
    paths = files(**(change if isinstance(change, dict) else {}))
    if change == 'plan':
        plan.write_text('{}')
    caller = agent()
    with pytest.raises(SystemExit):
        handoff.run(plan, paths[1:] if change == 'missing card' else paths, tmp_path / 'out.json', caller)
    assert not caller.seen and not (tmp_path / 'out.json').exists()
