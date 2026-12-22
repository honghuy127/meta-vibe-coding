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
        page, previous = payload['page'], payload['your_previous_actions']
        self.pages.append(page)
        assert 'available_actions' not in payload and 'download' not in payload['tasks'], 'Tasks never name controls'
        done = [h['action'] for h in previous]
        assert payload['idea_card']['if_asked_and_you_do_not_know'] == 'Say you do not know.', 'The card says what to do when unsure'
        assert len(payload['idea_card']['what_you_know']) == 4, 'The card gives facts to answer from'
        if 'answer' not in done:
            assert payload['idea_card']['change_of_mind'] == 'Nothing yet.', 'The change of mind must not shape the first answer'
        last = previous[-1] if previous else {}
        if last.get('page_status') == 'stopped' and '[Button: Retry the failed step]' in page:
            choice = ('retry', '')
        elif '[Button: Explore my idea]' in page:
            choice = ('describe_idea', 'A fictional idea in my words.')
        elif '[Button: Use this answer]' in page and 'answer' not in done:
            choice = ('answer', 'On my phone.')
        elif 'correct' not in done:
            choice = ('correct', payload['idea_card']['change_of_mind'])
        elif not any('browser' in h for h in previous):
            choice = ('download', '')  # Tried even while disabled; the page decides.
        else:
            choice = ('finish', '')
        return sim.Step(action=choice[0], text=choice[1], thinking_aloud='Scripted.', notes=f'Did {choice[0]}.')

    def teach_back(self, payload):
        assert ('final_page' in payload) != ('your_notes' in payload), 'Hidden teach-back must not include the page'
        return sim.TeachBack(answers=['Scripted.'] * 5)

    def preference(self, payload):
        assert sim.RESULT_HEADING in payload['first']['final_page'] and sim.RESULT_HEADING in payload['second']['final_page']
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
        assert tasks['actions_with_no_effect'] == 0 and not tasks['answered_only_i_dont_know']
        actions = [e['action'] for e in condition['events'] if e['type'] == 'action']
        assert ('retry' in actions) is fail
        assert len(condition['teach_back']) == 5
        calls = condition['product_calls']
        assert calls and all(c['path'] in ('/api/advance', '/api/chat') for c in calls)
        assert [c['failure']['code'] for c in calls if 'failure' in c] == (['timeout'] if fail else [])
        downloads = [e for e in condition['events'] if e.get('action') == 'download']
        assert len(downloads) == 1, 'The browser notice tells the participant the brief was saved'
        corrections = [e['text'] for e in condition['events'] if e.get('action') == 'correct']
        assert corrections == [sim.CARDS[condition['card']]['planned_correction']]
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


def event(action, status='finished', calls=1, **extra):
    return {'type': 'action', 'action': action, 'status_after': status, 'agent_calls': calls, **extra}


def test_scoring_counts_only_actions_that_reached_the_agent_and_any_attempt():
    events = [event('describe_idea', 'stopped'), event('describe_idea'),  # a second try, not a Retry
              event('correct', calls=0),  # blank: nothing was sent
              event('download', calls=0, downloaded='{}'),  # before any correction
              event('i_dont_know'), event('finish', None, 0)]
    tasks = sim.task_results(events)
    assert tasks['describe_idea'] and tasks['answer_question'] and tasks['answered_only_i_dont_know']
    assert not tasks['correct_requirement'] and not tasks['inspect_updated_view'] and not tasks['save_brief']
    corrected = events[:-1] + [event('correct'), event('finish', None, 0)]
    assert sim.task_results(corrected)['correct_requirement'] and not sim.task_results(corrected)['inspect_updated_view']


def test_the_driver_shows_the_fixed_page_text_a_visitor_reads():
    driver = sim.PageDriver('chat', create_app(ProductDouble()))
    try:
        page = driver.send({'cmd': 'view'})['page']
        assert 'No software is built or deployed.' in page and 'Recommendations can be wrong.' in page
        assert 'Notice: test-double' in page, 'The agent and data notices are on the first screen'
    finally:
        driver.close()


def test_scoring_follows_a_retry_past_actions_that_sent_nothing():
    events = [event('describe_idea'), event('answer'), event('correct', 'stopped'),
              {'type': 'action', 'action': 'ask_facilitator'}, event('open_developer_view', 'stopped', 0),
              event('retry'), event('download', calls=0, downloaded='{}')]
    tasks = sim.task_results(events)
    assert tasks['correct_requirement'] and tasks['inspect_updated_view'] and tasks['save_brief']
    replaced = [*events[:3], event('provisional', 'finished'), event('retry')]
    assert not sim.task_results(replaced)['correct_requirement'], 'A different request ends the attempt'


def test_a_refused_action_is_not_an_inspection():
    events = [event('correct'), event('open_compare', calls=0, refused='not available')]
    assert not sim.task_results(events)['inspect_updated_view']


def test_a_blank_answer_does_not_reveal_the_change_of_mind():
    class Blank(ScriptedParticipant):
        def step(self, payload):
            seen.append(payload['idea_card']['change_of_mind'])
            actions = [('describe_idea', 'A fictional idea.'), ('answer', ' '), ('finish', '')]
            choice = actions[len(seen) - 1]
            return sim.Step(action=choice[0], text=choice[1], thinking_aloud='Scripted.', notes='Scripted.')
    seen = []
    sim.run_condition(Blank(), sim.CARDS['A'], 'wrapper', create_app(ProductDouble()))
    assert seen == ['Nothing yet.'] * 3


def test_the_record_identifies_the_product_code_and_the_cli():
    assert {'src/meta_vibe_coding/core.py', 'src/meta_vibe_coding/app.py', 'requirements.lock'} <= set(sim.input_hashes())
    entry = sim.product_call('/api/chat', 200, {'usage': {'agent_version': 'fictional 1.0'}}, [])
    assert entry['usage']['agent_version'] == 'fictional 1.0'
