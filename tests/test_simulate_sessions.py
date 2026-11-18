"""Simulated-session plumbing with a scripted participant and product doubles; no inference."""

import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import simulate_sessions as sim  # noqa: E402
from meta_vibe_coding.app import create_app  # noqa: E402
from meta_vibe_coding.core import FlowError  # noqa: E402
from meta_vibe_coding.models import Usage  # noqa: E402
from test_chat import reply  # noqa: E402
from test_flow import result  # noqa: E402


class ProductDouble:
    """Asks one question, then gives a provisional result; fails once if told to."""

    def __init__(self, fail_correction=False):
        self.fail_correction, self.failed = fail_correction, False

    async def assess(self, state, provisional):
        if self.fail_correction and not self.failed and state.turns and 'Actually' in state.turns[-1].text:
            self.failed = True
            error = FlowError('timeout', 'Scripted timeout.')
            error.invoked = False
            raise error
        question = None if state.turns or provisional else {'topic': 'usage.where', 'text': 'Where will you use it?',
                                                            'decision': 'Changes the devices.'}
        facts = {**{k: v.model_dump() for k, v in state.facts.items()},
                 'goal': {'value': state.raw_intent, 'status': 'confirmed', 'source_turn_ids': ['t0']}}
        return result(state, facts=facts, question=question, disposition='provisional'), Usage(agent='double', elapsed_seconds=0)

    async def chat(self, conversation_input, started_at):
        import json
        owner_turns = [t for t in json.loads(conversation_input)['conversation'] if t['role'] == 'owner']
        if self.fail_correction and not self.failed and 'Actually' in owner_turns[-1]['text']:
            self.failed = True
            error = FlowError('timeout', 'Scripted timeout.')
            error.invoked = False
            raise error
        return reply(question=len(owner_turns) == 1, disposition='provisional'), Usage(agent='double', elapsed_seconds=0)


class ScriptedParticipant:
    """Does the five tasks in order, retrying once if a step stops."""

    def __init__(self):
        self.calls, self.pages = [], []

    def step(self, payload):
        self.pages.append(payload['page'])
        if sim.RESULT_HEADING not in payload['page']:
            assert payload['idea_card']['change_of_mind'].startswith('Not yet'), 'The correction must not leak early'
        actions, done = payload['available_actions'], [h['action'] for h in payload['your_previous_actions']]
        last = payload['your_previous_actions'][-1] if payload['your_previous_actions'] else {}
        if last.get('page_status') == 'stopped' and 'retry' in actions:
            choice = ('retry', '')
        elif 'describe_idea' in actions:
            choice = ('describe_idea', 'A fictional idea in my words.')
        elif 'answer' in actions and 'answer' not in done:
            choice = ('answer', 'On my phone.')
        elif 'correct' not in done:
            choice = ('correct', 'Actually, members only.')
        elif 'download' in actions and not any('browser' in h for h in payload['your_previous_actions']):
            choice = ('download', '')
        else:
            choice = ('finish', '')
        return sim.Step(action=choice[0], text=choice[1], thinking_aloud='Scripted.', notes=f'Did {choice[0]}.')

    def teach_back(self, payload):
        assert ('final_page' in payload) != ('your_notes' in payload), 'Hidden teach-back must not include the page'
        return sim.TeachBack(answers=['Scripted.'] * 5)

    def preference(self, payload):
        return sim.Preference(preferred='no preference', why='Scripted.')


@pytest.mark.parametrize('fail', [False, True])
def test_both_interfaces_complete_the_five_tasks_through_the_real_controllers(fail):
    participant = ScriptedParticipant()
    record = sim.run_participant(1, participant, lambda: create_app(ProductDouble(fail_correction=fail)))
    assert [c['interface'] for c in record['conditions']] == ['wrapper', 'chat']
    for condition in record['conditions']:
        tasks = condition['tasks']
        assert all(tasks[key] for key in ('describe_idea', 'answer_question', 'correct_requirement',
                                          'inspect_updated_view', 'save_brief')), (condition['interface'], tasks)
        assert tasks['actions_refused_by_page'] == 0
        actions = [e['action'] for e in condition['events'] if e['type'] == 'action']
        assert ('retry' in actions) is fail
        assert len(condition['teach_back']) == 5
        calls = condition['product_calls']
        assert calls and all(c['path'] in ('/api/advance', '/api/chat') for c in calls)
        assert [c['failure']['code'] for c in calls if 'failure' in c] == (['timeout'] if fail else [])
        downloads = [e for e in condition['events'] if e.get('action') == 'download']
        assert len(downloads) == 1, 'The browser notice tells the participant the brief was saved'
    stopped = [p for p in participant.pages if 'Stopped, not running' in p]
    assert bool(stopped) is fail, 'A failure is visible to the participant as stopped'
    assert any('One thing that could change the solution' in p for p in participant.pages)


def test_a_participant_cannot_use_a_control_the_page_does_not_show():
    driver = sim.PageDriver('wrapper', create_app(ProductDouble()))
    try:
        state = driver.send({'cmd': 'view'})
        assert state['actions'] == ['describe_idea']
        refused = driver.send({'cmd': 'act', 'action': 'download', 'text': ''})
        assert 'not available' in refused['refused']
    finally:
        driver.close()


def test_operator_log_lines_are_kept_without_owner_text():
    entry = sim.product_call('/api/advance', 200, {'error': {'code': 'invalid_output', 'message': 'M.', 'retry': True,
        'next_action': 'X'}, 'usage': None, 'server_calls_left': 2, 'state': {'raw_intent': 'private-fictional-text'}},
        ['Agent output rejected: facts: Value error, The resulting facts need a goal'])
    assert entry == {'path': '/api/advance', 'status': 200, 'failure': {'code': 'invalid_output', 'message': 'M.', 'retry': True},
                     'server_calls_left': 2, 'server_log': ['Agent output rejected: facts: Value error, The resulting facts need a goal']}


def test_the_page_is_shown_after_a_request_started_by_a_handler_settles():
    driver = sim.PageDriver('chat', create_app(ProductDouble()))
    try:
        driver.send({'cmd': 'act', 'action': 'describe_idea', 'text': 'A fictional idea.'})
        state = driver.send({'cmd': 'act', 'action': 'i_dont_know', 'text': ''})
        assert sim.status_after(state['page']) == 'finished'
    finally:
        driver.close()
