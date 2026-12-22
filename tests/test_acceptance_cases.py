"""The acceptance-case runner with scripted operator, owner and product; no inference."""

import json
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import acceptance_cases as cases  # noqa: E402
from meta_vibe_coding.app import create_app  # noqa: E402
from meta_vibe_coding.core import FlowError  # noqa: E402
from meta_vibe_coding.models import Usage  # noqa: E402
from test_chat import reply  # noqa: E402
from test_simulate_sessions import scripted  # noqa: E402


class Product:
    """Asks this many questions, unless a result is requested."""

    def __init__(self, questions, fail_at=None):
        self.questions, self.fail_at, self.inputs = questions, fail_at, []

    async def chat(self, conversation_input, started_at):
        data = json.loads(conversation_input)
        self.inputs.append(data)
        if len(self.inputs) == self.fail_at:
            raise FlowError('timeout', 'Scripted timeout.')
        ask = self.questions > 0 and not data['request_provisional']
        self.questions -= ask
        return reply(question=ask, disposition='needs_answer' if ask else 'provisional'), Usage(agent='double', elapsed_seconds=0)

    def owner_messages(self):
        return [turn['text'] for turn in self.inputs[-1]['conversation'] if turn['role'] == 'owner']


class Chooses:
    def __init__(self, *choices):
        self.choices, self.asked = list(choices), []

    def choose(self, question, facts):
        self.asked.append((question, facts))
        numbers, other = self.choices.pop(0) if self.choices else ([], True)
        return cases.Choice(facts=numbers, asks_something_else=other)


def run(case_id, product, operator, *owner):
    return cases.run_case(cases.CASES[case_id], create_app(product), operator, scripted(*(owner or [('finish', '')])), {})


def test_requests_and_variations_are_the_published_ones():
    text = ' '.join((ROOT / 'docs/level-0.md').read_text().split())
    assert list(cases.CASES) == [f'C0{n}' for n in range(1, 8)]
    for case in cases.CASES.values():
        assert re.search(rf"\| {case['id']} — [^|]*“{re.escape(case['request'])}”", text)
        if case['variation'] and case['variation']['id'] != 'V02':
            assert f"“{case['variation']['text']}”" in text
    assert cases.CASES['C05']['variation']['text'].startswith('I do not know')


def test_only_the_facts_a_question_asks_for_are_sent_word_for_word():
    product, operator = Product(3), Chooses(([1], False), ([0, 0, 9], True), ([], True))
    record = run('C03', product, operator)
    facts = cases.CASES['C03']['facts']
    assert product.owner_messages() == [cases.CASES['C03']['request'], facts[1], f'{facts[0]} The rest of your question I do not know.', 'I do not know.']
    assert 'Where will you use it?' in operator.asked[0][0] and 'variation' not in record
    assert record['base']['can_save'] and record['base']['brief']['schema'] == 'chat-brief-2'
    assert 'no longer saved' not in json.dumps(record)
    assert 'The brief is this plan as a file.' in record['base']['page']


def test_a_variation_follows_the_base_result_and_removes_what_it_replaces():
    product, operator = Product(9), Chooses()
    record = run('C01', product, operator)
    assert [step['action'] for step in record['steps']] == ['describe_idea', *['i_dont_know'] * 3, 'provisional', 'correct', 'i_dont_know']
    assert len(product.inputs) == 7 and record['after_variation']['can_save'] and record['base']['can_save']
    assert cases.CASES['C01']['facts'][1] not in operator.asked[-1][1] and len(operator.asked[-1][1]) == 3
    left = [f for i, f in enumerate(cases.CASES['C02']['facts']) if i not in cases.CASES['C02']['variation']['replaces']]
    assert {'Keep the originals.', 'Put the date in front of each name.'} < set(left) and 'metadata' not in ' '.join(left)
    assert cases.CASES['C01']['variation']['text'] in product.owner_messages()


def test_an_unknown_already_given_as_an_answer_is_not_sent_again():
    record = run('C05', Product(1), Chooses(([4], False)))
    assert record['variation']['delivered_as'].startswith('an answer') and 'after_variation' not in record


def test_without_a_base_result_the_variation_is_not_sent():
    class Fails:
        async def chat(self, conversation_input, started_at):
            raise FlowError('timeout', 'Scripted timeout.')
    record = run('C01', Fails(), Chooses())
    assert [step['action'] for step in record['steps']] == ['describe_idea', 'retry']
    assert record['variation']['not_run'] and 'after_variation' not in record and not record['base']['can_save']


def test_a_variation_the_page_did_not_send_is_not_recorded_as_delivered():
    class Slow(Product):
        async def chat(self, conversation_input, started_at):
            if len(self.inputs) in (0, 2):
                self.inputs.append(None)
                raise FlowError('timeout', 'Scripted timeout.')
            return await super().chat(conversation_input, started_at)
    product = Slow(9)
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(FlowError, 'charged', lambda self: True)  # The double starts no process, but each attempt counts.
        record = run('C01', product, Chooses())
    assert record['base']['can_save'] and len(product.inputs) == 7
    assert 'reached its limit' in record['variation']['not_run'] and 'after_variation' not in record


def test_a_variation_the_server_refused_is_not_recorded_as_delivered():
    class Refuses(Product):
        async def chat(self, conversation_input, started_at):
            if cases.CASES['C01']['variation']['text'] in conversation_input:
                raise FlowError('too_long', 'Scripted refusal.')
            return await super().chat(conversation_input, started_at)
    record = run('C01', Refuses(1), Chooses(([0], False)))
    assert record['base']['can_save'] and 'after_variation' not in record
    assert 'Scripted refusal' in record['variation']['not_assessed'] and 'delivered_as' not in record['variation']


def test_an_answer_the_server_refused_is_not_recorded_as_a_delivered_variation():
    class Refuses(Product):
        async def chat(self, conversation_input, started_at):
            if cases.CASES['C05']['variation']['text'] in conversation_input:
                raise FlowError('too_long', 'Scripted refusal.')
            return await super().chat(conversation_input, started_at)
    record = run('C05', Refuses(1), Chooses(([4], False)))
    assert record['base']['can_save'] and record['base']['brief']['not_assessed']
    assert record['variation']['not_assessed'] and 'delivered_as' not in record['variation']


def test_the_owner_is_reminded_of_every_answer_that_was_sent():
    seen = []

    class Reads:
        def step(self, payload):
            seen.append(payload)
            return owner.step(payload)

        def __getattr__(self, name):
            return getattr(owner, name)
    owner = scripted(('finish', ''))
    cases.run_case(cases.CASES['C06'], create_app(Product(1)), Chooses(), Reads(), {})
    assert seen[0]['idea_card']['what_you_told_the_page'] == ['I do not know.']


def test_a_failed_step_is_retried_once_and_stays_in_the_record():
    record = run('C04', Product(0, fail_at=1), Chooses())
    assert [(s['action'], s['status']) for s in record['steps']] == [('describe_idea', 'stopped'), ('retry', 'finished')]


@pytest.mark.parametrize('saves', [False, True])
def test_the_owner_reads_and_may_save_but_sends_nothing(saves):
    product = Product(0)
    record = run('C07', product, Chooses(), ('correct', 'Something else.'), *([('download', '')] if saves else []), ('finish', ''))
    assert len(product.inputs) == 1 and record['owner_events'][0]['refused']
    assert record['owner_saved_brief'] is saves and record['teach_back'][0]['answer_page_shown'] == 'Scripted.'
