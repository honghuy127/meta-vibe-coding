"""Simulated-session plumbing with a scripted participant and product doubles; no inference."""

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import simulate_sessions as sim  # noqa: E402
from meta_vibe_coding.app import create_app  # noqa: E402
from meta_vibe_coding.core import FlowError  # noqa: E402
from meta_vibe_coding.models import Usage  # noqa: E402
from test_chat import reply  # noqa: E402


class ProductDouble:
    """Asks one question, then gives a provisional result; fails once if told to."""

    def __init__(self, fail_correction=False):
        self.fail_correction, self.failed = fail_correction, False

    async def chat(self, conversation_input, started_at):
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
        assert len(payload['idea_card']['what_you_know']) == 8, 'The card gives facts to answer from'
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


@pytest.mark.parametrize('fail', [False, True])
def test_both_ideas_complete_the_five_tasks_through_the_real_page(fail, monkeypatch):
    monkeypatch.setitem(sim.ORDERS, 1, ['M', 'N'])
    participant = ScriptedParticipant()
    record = sim.run_participant(1, participant, lambda: create_app(ProductDouble(fail_correction=fail)))
    assert [c['card'] for c in record['conditions']] == sim.ORDERS[1]
    for condition in record['conditions']:
        tasks = condition['tasks']
        assert all(tasks[key] for key in ('describe_idea', 'answer_question', 'correct_requirement',
                                          'inspect_updated_view', 'save_brief')), (condition['card'], tasks)
        assert tasks['actions_with_no_effect'] == 0 and not tasks['answered_only_i_dont_know']
        actions = [e['action'] for e in condition['events'] if e['type'] == 'action']
        assert ('retry' in actions) is fail
        assert len(condition['teach_back']) == 5
        assert 'no longer saved' not in json.dumps(condition), 'The page driver must keep what the page stores'
        calls = condition['product_calls']
        assert calls and all(c['path'] == '/api/chat' for c in calls)
        assert [c['failure']['code'] for c in calls if 'failure' in c] == (['timeout'] if fail else [])
        downloads = [e for e in condition['events'] if e.get('action') == 'download']
        assert len(downloads) == 1, 'The browser notice tells the participant the brief was saved'
        corrections = [e['text'] for e in condition['events'] if e.get('action') == 'correct']
        assert corrections == [sim.CARDS[condition['card']]['planned_correction']]
    stopped = [p for p in participant.pages if 'Status: Not sent to the agent' in p]
    assert bool(stopped) is fail, 'A failure is visible to the participant'
    assert any('One thing that could change the solution' in p for p in participant.pages)


def test_a_participant_cannot_use_a_control_the_page_does_not_show():
    driver = sim.PageDriver(create_app(ProductDouble()))
    try:
        state = driver.send({'cmd': 'view'})
        assert state['actions'] == ['describe_idea']
        refused = driver.send({'cmd': 'act', 'action': 'download', 'text': ''})
        assert 'not available' in refused['refused']
    finally:
        driver.close()


def test_operator_log_lines_are_kept_without_owner_text():
    entry = sim.product_call('/api/chat', 200, {'error': {'code': 'invalid_output', 'message': 'M.', 'retry': True,
        'next_action': 'X'}, 'usage': None, 'server_calls_left': 2, 'session': {'text': 'private-fictional-text'}},
        ['Agent output rejected: facts: Value error, The resulting facts need a goal'])
    assert entry == {'path': '/api/chat', 'status': 200, 'failure': {'code': 'invalid_output', 'message': 'M.', 'retry': True},
                     'server_calls_left': 2, 'server_log': ['Agent output rejected: facts: Value error, The resulting facts need a goal']}


def test_the_page_is_shown_after_a_request_started_by_a_handler_settles():
    driver = sim.PageDriver(create_app(ProductDouble()))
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
    driver = sim.PageDriver(create_app(ProductDouble()))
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
    events = [event('correct'), event('open_developer_view', calls=0, refused='not available')]
    assert not sim.task_results(events)['inspect_updated_view']


def test_a_blank_answer_does_not_reveal_the_change_of_mind():
    class Blank(ScriptedParticipant):
        def step(self, payload):
            seen.append(payload['idea_card']['change_of_mind'])
            actions = [('describe_idea', 'A fictional idea.'), ('answer', ' '), ('finish', '')]
            choice = actions[len(seen) - 1]
            return sim.Step(action=choice[0], text=choice[1], thinking_aloud='Scripted.', notes='Scripted.')
    seen = []
    sim.run_condition(Blank(), next(iter(sim.CARDS.values())), create_app(ProductDouble()))
    assert seen == ['Nothing yet.'] * 3


def test_the_record_identifies_the_product_code_and_the_cli():
    assert {'src/meta_vibe_coding/core.py', 'src/meta_vibe_coding/app.py', 'requirements.lock'} <= set(sim.input_hashes())
    entry = sim.product_call('/api/chat', 200, {'usage': {'agent_version': 'fictional 1.0'}}, [])
    assert entry['usage']['agent_version'] == 'fictional 1.0'


def scripted(*actions):
    class Fixed(ScriptedParticipant):
        def __init__(self):
            super().__init__()
            self.left = list(actions)

        def step(self, payload):
            action, text = self.left.pop(0)
            if text == 'change of mind':
                text = payload['idea_card']['change_of_mind']
            return sim.Step(action=action, text=text, thinking_aloud='Scripted.', notes='Scripted.')
    return Fixed()


def test_an_addition_before_the_change_of_mind_is_not_the_correction():
    early = [('describe_idea', 'A fictional idea.'), ('correct', 'There are eight teams.')]
    card = next(iter(sim.CARDS.values()))
    tasks = sim.run_condition(scripted(*early, ('download', ''), ('finish', '')), card, create_app(ProductDouble()))['tasks']
    assert not (tasks['correct_requirement'] or tasks['inspect_updated_view'] or tasks['save_brief'])


def test_a_blank_entry_is_no_inspection_and_a_typed_unknown_is_an_unknown():
    events = [event('describe_idea'), event('answer', text='I don\u2019t know.'), event('correct'), event('correct', calls=0, text=' ')]
    tasks = sim.task_results(events)
    assert tasks['answered_only_i_dont_know'] and not tasks['inspect_updated_view'] and tasks['actions_with_no_effect'] == 1


def test_an_interrupted_run_keeps_the_finished_session_and_the_started_one(tmp_path, monkeypatch):
    class Stops(ScriptedParticipant):
        def __init__(self, *_):
            super().__init__()
            self.teach_backs = 0

        def step(self, payload):
            if self.teach_backs == 2 and payload['your_previous_actions']:
                raise RuntimeError('Fictional stop in the second idea.')
            return super().step(payload)

        def teach_back(self, payload):
            self.teach_backs += 1
            if self.teach_backs == 1:
                raise ValueError('Fictional unusable reply.')
            return super().teach_back(payload)
    monkeypatch.setitem(sim.ORDERS, 1, ['M', 'N'])
    monkeypatch.setattr(sim, 'ModelParticipant', Stops)
    monkeypatch.setattr(sim.agents, 'CodingAgent', ProductDouble)
    for name in ('MVC_AGENT', 'MVC_ENABLE_AGENT', 'MVC_AGENT_MODEL', 'MVC_AGENT_MAX_CALLS', 'MVC_AGENT_ENV'):
        monkeypatch.setenv(name, '')  # main() sets these; restore them afterwards.
    monkeypatch.delenv('MVC_REQUEST_TIMEOUT_SECONDS', raising=False)
    with pytest.raises(RuntimeError):
        sim.main(['run', '--output', str(tmp_path / 'out.json'), '--participants', '1'])
    record = json.loads((tmp_path / 'out.json').read_text())
    first, second = record['participants'][0]['conditions']
    assert first['tasks']['save_brief'] and [row['first_answer_page_hidden'] for row in first['teach_back']] == [None] * 5
    assert second['product_calls'] and 'tasks' not in second and record['stopped']['participant'] == 1


def test_one_idea_card_can_be_run_alone(monkeypatch, tmp_path):
    monkeypatch.setattr(sim, 'ModelParticipant', lambda number, model: ScriptedParticipant())
    monkeypatch.setattr(sim.agents, 'CodingAgent', ProductDouble)
    for name in ('MVC_AGENT', 'MVC_ENABLE_AGENT', 'MVC_AGENT_MODEL', 'MVC_AGENT_MAX_CALLS', 'MVC_AGENT_ENV'):
        monkeypatch.setenv(name, '')  # main() sets these; restore them afterwards.
    monkeypatch.delenv('MVC_REQUEST_TIMEOUT_SECONDS', raising=False)
    assert sim.main(['run', '--output', str(tmp_path / 'out.json'), '--participants', '1', '--card', 'N']) == 0
    record = json.loads((tmp_path / 'out.json').read_text())
    assert [c['card'] for c in record['participants'][0]['conditions']] == ['N'] and 'stopped' not in record


def test_a_brief_saved_before_the_last_correction_does_not_count():
    def act(action, **more):
        return {'type': 'action', 'action': action, 'text': 'x', 'status_after': 'finished', 'change_shown': True, **more}
    early = [act('describe_idea', agent_calls=1), act('answer', agent_calls=1), act('correct', agent_calls=1),
             act('download', downloaded='{}'), act('correct', agent_calls=1)]
    assert sim.task_results(early + [act('finish')])['save_brief'] is False
    assert sim.task_results(early + [act('download', downloaded='{}')])['save_brief'] is True


def test_answers_given_before_a_stop_in_the_teach_back_are_kept():
    class StopsWithThePage(ScriptedParticipant):
        def teach_back(self, payload):
            if 'final_page' in payload:
                raise TimeoutError('Fictional timeout.')
            return super().teach_back(payload)
    record = {}
    with pytest.raises(TimeoutError):
        sim.run_condition(StopsWithThePage(), sim.CARDS['M'], create_app(ProductDouble()), record)
    assert [row['first_answer_page_hidden'] for row in record['teach_back']] == ['Scripted.'] * 5
    assert [row['answer_page_shown'] for row in record['teach_back']] == [None] * 5
    assert record['tasks']['save_brief'] and record['final_page']


class Settles(ScriptedParticipant):
    def __init__(self, *replies):
        super().__init__()
        self.replies = list(replies)

    def settle(self, payload):
        assert '1. Where it is used. [Text box]' in payload['page'] and len(payload['idea_card']['what_you_know']) == 8
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        return sim.Settled(answers=[{'number': n, 'text': t} for n, t in reply])


HERE = [(1, ' At the hall. ')]


class FailsWhenSettling(ProductDouble):
    def __init__(self, times):
        super().__init__()
        self.times = times

    async def chat(self, conversation_input, started_at):
        if self.times and 'At the hall.' in conversation_input:
            self.times -= 1
            raise FlowError('timeout', 'Scripted timeout.')
        return await super().chat(conversation_input, started_at)


@pytest.mark.parametrize('replies, failures, outcome', [
    ([HERE], 0, 'assessed'), ([[(7, 'x')], HERE], 0, 'assessed'), ([RuntimeError('Scripted.'), HERE], 0, 'assessed'), ([HERE], 1, 'assessed'),
    ([[]], 0, 'nothing answered'), ([[(1, '  ')]], 0, 'nothing answered'), ([[(7, 'x')], [(1, 'x'), (1, 'y')]], 0, 'unusable reply'), ([HERE], 2, 'failed')])
def test_the_open_decisions_are_answered_once_between_two_briefs(replies, failures, outcome):
    participant = Settles(*replies)
    record = sim.run_condition(participant, sim.CARDS['M'], create_app(FailsWhenSettling(failures)), settle=True)
    step = record['settle']
    assert step['outcome'] == outcome and record['tasks']['save_brief'] and 'teach_back' not in record
    assert step['brief_before'] == [e['downloaded'] for e in record['events'] if e.get('downloaded')][-1]
    before = json.loads(step['brief_before'])['owner_messages']
    assert [m['text'] for m in before] == [m['text'] for m in step['said_before']]
    assert any('### Open decisions\n- Where it is used.' in page for page in participant.pages)
    assert not any('Text box]\n[Button: Update the plan' in page or 'Answer what you can' in page for page in participant.pages), 'No boxes before the step'
    if outcome == 'assessed':
        assert json.loads(step['brief_after'])['owner_messages'] == [*before, {'question_shown': {'text': 'Where it is used.'}, 'text': 'At the hall.'}]
        assert step['said_after'] == [*step['said_before'], {'asked': 'Where it is used.', 'text': 'At the hall.'}]
    else:
        assert step['brief_after'] is None


def test_a_result_that_can_no_longer_be_saved_is_an_outcome_of_the_step():
    class Blocks(ProductDouble):
        async def chat(self, conversation_input, started_at):
            answer, usage = await super().chat(conversation_input, started_at)
            if 'At the hall.' in conversation_input:
                answer.developer_view.disposition = 'needs_answer'
            return answer, usage
    record = sim.run_condition(Settles(HERE), sim.CARDS['M'], create_app(Blocks()), settle=True)
    assert record['settle']['outcome'] == 'no brief' and record['settle']['brief_after'] is None
