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
    def write(outcomes=(), sent='Members only.', **change):
        paths = []
        for card in handoff.sim.CARDS:
            idea = {'question_shown': None, 'text': f'Idea {card}'}
            answer = {'question_shown': {'text': 'Who sees it?'}, 'text': 'Members only.'}
            said = [{'text': f'Idea {card}'}, {'asked': 'Who sees it?', 'text': sent}]
            step = {'outcome': dict(outcomes).get(card, 'assessed'), 'brief_before': json.dumps({'owner_messages': [idea]}), 'said_before': said[:1],
                    'brief_after': json.dumps({'owner_messages': [idea, answer]}), 'said_after': said}
            paths.append(tmp_path / f'{card}.json')
            paths[-1].write_text(json.dumps({'settle': True, 'git_dirty': False, 'input_hashes': handoff.sim.input_hashes(), 'finished_at_utc': 'now',
                                             'participants': [{'conditions': [{'card': card, 'settle': step}]}], **change}))
        return paths
    return write


def test_both_briefs_of_every_idea_are_planned_and_reviewed_blind(plan, files, tmp_path):
    caller = agent()
    record = handoff.run(plan, files(), tmp_path / 'out.json', caller)
    assert record['calls'] == len(caller.seen) == 24
    for role, payload in caller.seen:
        assert set(payload) == ({'brief'} if role == 'planner' else {'owner_said', 'owner_also_knows', 'plan'})
    assert record['rows'][0]['after']['owner_said'][1] == {'answers_question': 'Who sees it?', 'owner': 'Members only.'}
    with pytest.raises(FileExistsError):
        handoff.run(plan, files(), tmp_path / 'out.json', caller)
    assert len(caller.seen) == 24


def asks(role, card, later):
    return 'must ask first' if role == 'codex' and card in 'MN' and not later else 'can start'


MISSING = 'none: a step, plan or review is missing'


@pytest.mark.parametrize('caller, outcomes, conclusion, calls', [
    (agent(asks), {}, 'keep the step', 24),
    (agent(asks), {'M': 'nothing answered'}, 'take the step out', 18),
    (agent(), {}, 'take the step out', 24),
    (agent(asks, lambda role, card, later: [error()] if role == 'claude' and card == 'P' and later else []), {}, 'take the step out', 24),
    (agent(asks, lambda role, card, later: [error('unsupported claim'), error(consequential=False)] if later else []), {}, 'keep the step', 24),
    (agent(asks, fail=lambda role, card, later: role == 'claude' and card == 'P'), {}, MISSING, 24),
    (agent(asks), dict.fromkeys('MNOP', 'not offered'), 'take the step out', 0),
    (agent(asks), {'P': 'no brief'}, 'take the step out', 18),
    (agent(asks), {'P': 'failed'}, MISSING, 0),
    (agent(asks), {'P': 'unusable reply'}, MISSING, 0)])
def test_the_rule_decides_and_no_call_is_made_that_cannot_change_it(plan, files, tmp_path, caller, outcomes, conclusion, calls):
    record = handoff.run(plan, files(outcomes), tmp_path / 'out.json', caller)
    assert (record['summary']['conclusion'], record['calls'], len(caller.seen)) == (conclusion, calls, calls)
    caller.seen.clear()


def test_a_missing_plan_ends_the_run_before_any_review(plan, files, tmp_path):
    seen = []

    def caller(role, *_):
        seen.append(role)
        return {'role': role, 'failure': 'Scripted.'}
    assert handoff.run(plan, files(), tmp_path / 'out.json', caller)['summary']['conclusion'] == MISSING
    assert seen == ['planner'] * 8


@pytest.mark.parametrize('events, usable', [
    ([], True), ([{'type': 'item.completed', 'item': {'type': 'command_execution'}}], False), ([{'type': 'turn.failed'}], False)])
def test_a_codex_review_counts_only_from_a_completed_turn_without_tools(monkeypatch, events, usable):
    text = json.dumps({'errors': [], 'readiness': 'can start', 'reason': 'Scripted.'})
    lines = [{'type': 'item.completed', 'item': {'type': 'agent_message', 'text': text}}, {'type': 'turn.completed', 'usage': {}}]
    lines = [*lines, *events] if events and events[0]['type'] == 'turn.failed' else [*events, *lines]

    async def run_cli(*_, **__):
        return '\n'.join(map(json.dumps, lines))
    monkeypatch.setattr(handoff.agents, 'run_cli', run_cli)
    assert ('result' in handoff.call('codex', 'P', handoff.Review, {})) is usable


def test_only_errors_with_a_real_quote_count():
    said = [{'owner': 'Members only.'}]
    assert handoff.checked(error(), PLAN, said)
    assert not handoff.checked(error(plan_quote='not in the plan'), PLAN, said)
    assert handoff.checked(error('lost requirement', '', 'members only'), PLAN, said)
    assert not handoff.checked(error('lost requirement', 'Publish the list', ''), PLAN, said)


@pytest.mark.parametrize('change', [{'input_hashes': {}}, {'settle': False}, {'git_dirty': True}, {'sent': 'Anyone.'}, 'plan', 'missing card'])
def test_other_inputs_than_the_frozen_ones_are_refused_before_any_call(plan, files, tmp_path, change):
    paths = files(**(change if isinstance(change, dict) else {}))
    if change == 'plan':
        plan.write_text('{}')
    caller = agent()
    with pytest.raises(SystemExit):
        handoff.run(plan, paths[1:] if change == 'missing card' else paths, tmp_path / 'out.json', caller)
    assert not caller.seen and not (tmp_path / 'out.json').exists()
