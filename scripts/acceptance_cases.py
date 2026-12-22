"""The Level 0 acceptance cases C01 to C07 with V01 to V03, through the real page. Evaluation tooling, not product.

A script plays the operator of docs/level-0.md: it sends the exact request and variation, and a small model only
chooses which listed facts a question asks for. A simulated owner then reads the final page. Rating is not done here.

    acceptance_cases.py run --case C01 --output FILE
"""
import argparse, hashlib, json, os, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import simulate_sessions as sim  # noqa: E402
from meta_vibe_coding import agents  # noqa: E402
from meta_vibe_coding.app import create_app  # noqa: E402
from meta_vibe_coding.models import IDEA_ASSESSMENTS, Model  # noqa: E402

CASES_PATH = 'artifacts/l0-acceptance-cases-v11.json'
CASES = {case['id']: case for case in json.loads((sim.REPO / CASES_PATH).read_text())['cases']}
BASE_QUESTIONS = 3  # answered before a variation, so that calls are left for it
OWNER_STEPS = 6
UNKNOWN = 'I do not know.'
REST_UNKNOWN = 'The rest of your question I do not know.'


class Choice(Model):
    facts: list[int]
    asks_something_else: bool


OPERATOR = """You help run a usability test. You get one question that a software-advice page asked, and a numbered list
of facts. Return in facts the numbers of the facts that answer what the question asks, and only those: not facts that are
merely related. Set asks_something_else to true if the question also, or only, asks for something no listed fact answers.
Do not answer the question yourself."""
OWNER_TASKS = """You already described your idea and answered the page's questions; they are on your card. Now, at your own pace:
1. Read the result.
2. Do whatever you would do next, if anything.
Then tell the facilitator you are done. Take one action per turn. "notes" is your own notepad (at most five short lines,
rewritten each turn). "thinking_aloud" says what you think is happening on the page."""
OWNER_ACTIONS = ('open_developer_view', 'download', 'ask_facilitator', 'finish')


class Operator(sim.ModelParticipant):
    def __init__(self, model: str):
        self.model, self.calls = model, []

    def system(self) -> str:
        return OPERATOR

    def choose(self, question: str, facts: list[str]) -> Choice:
        return self.ask(Choice, {'question': question, 'facts': dict(enumerate(facts))})


def shown_question(page: str) -> str | None:
    return page.split(sim.QUESTION_HEADING + '\n')[1].split('\n[Text box')[0] if sim.QUESTION_HEADING in page else None


def run_case(case: dict, app, operator, owner, record: dict) -> dict:
    driver = sim.PageDriver(app)
    record.update(case=case['id'], steps=(steps := []), product_calls=driver.calls)
    said, facts = [], list(case['facts'])

    def act(action: str, text: str = '', **more) -> str:
        """Do one thing on the page, and press Retry once if it stopped."""
        for attempt in (action, 'retry'):
            before = len(driver.calls)
            state = driver.send({'cmd': 'act', 'action': attempt, 'text': text})
            if state.get('refused'):
                raise RuntimeError(f"{case['id']}: {state['refused']}")
            steps.append({'action': attempt, 'text': text if attempt == action else '', **(more if attempt == action else {}),
                          'agent_calls': len(driver.calls) - before, 'status': sim.status_after(state['page']), 'page': state['page']})
            if steps[-1]['status'] == 'finished' or 'retry' not in state['actions']:
                break
        return state['page']

    def reply(page: str) -> str:
        question = shown_question(page)
        choice = operator.choose(question, facts)
        chosen = [facts[i] for i in sorted(set(choice.facts)) if 0 <= i < len(facts)]
        chosen_text = ' '.join(chosen + ([REST_UNKNOWN] if choice.asks_something_else and chosen else []))
        said.extend(chosen)
        note = {'question': question, 'facts_given': chosen, 'asks_something_else': choice.asks_something_else}
        return act('answer', chosen_text, **note) if chosen else act('i_dont_know', UNKNOWN, **note)

    def settle(page: str, questions: int) -> str:
        """Answer up to this many questions, then ask for a result if the page still wants an answer."""
        while shown_question(page) and questions:
            page, questions = reply(page), questions - 1
        if 'provisional' in driver.send({'cmd': 'view'})['actions']:
            page = act('provisional')
        return page

    def result(name: str):
        state = driver.send({'cmd': 'brief'})
        record[name] = {'page': state['page'], 'can_save': state['can_save'], 'brief': json.loads(state['brief']) if state['can_save'] else state['brief']}

    try:
        variation = case['variation']
        settle(act('describe_idea', case['request']), BASE_QUESTIONS if variation else IDEA_ASSESSMENTS)
        result('base')
        if variation and not record['base']['can_save']:
            record['variation'] = {'id': variation['id'], 'not_run': 'There is no base result to change.'}
        elif variation and variation['text'] in said:
            # The server can refuse an answer, so the brief decides whether the result covers it.
            covered = any(variation['text'] in message['text'] for message in record['base']['brief']['owner_messages'])
            record['variation'] = {'id': variation['id'], **({'delivered_as': 'an answer to a question before the base result'} if covered
                                   else {'not_assessed': 'It was given as an answer, but the result does not take it into account.'})}
        elif variation:
            facts = [fact for i, fact in enumerate(facts) if i not in variation['replaces']]
            before = len(driver.calls)
            page = act('correct', variation['text'])
            if len(driver.calls) == before:
                record['variation'] = {'id': variation['id'], 'not_run': 'The page did not send it: ' + page.split('Status: ')[-1].splitlines()[0]}
            elif steps[-1]['status'] != 'finished':
                record['variation'] = {'id': variation['id'], 'not_assessed': page.split('Status: ')[-1].splitlines()[0]}
            else:
                settle(page, 1)
                record['variation'] = {'id': variation['id'], 'delivered_as': 'a correction after the base result'}
                result('after_variation')
        calls = len(driver.calls)
        read_as_owner(case, driver, owner, record, [step['text'] for step in steps if step['text'] and step['agent_calls']])
        assert len(driver.calls) == calls, 'The owner must not send anything to the product'
    finally:
        driver.close()
    return record


def read_as_owner(case: dict, driver, owner, record: dict, messages: list[str]):
    record['owner_events'] = events = []
    history, notes = [], ''
    state = driver.send({'cmd': 'view'})
    for _ in range(OWNER_STEPS):
        payload = {'idea_card': {'idea': case['request'], 'what_you_told_the_page': messages[1:]}, 'tasks': OWNER_TASKS,
                   'controls': '\n'.join(line for line in sim.CONTROLS.splitlines()
                                         if not line.startswith('- ') or line[2:].split(':')[0] in OWNER_ACTIONS),
                   'your_notes_so_far': notes, 'your_previous_actions': history, 'page': state['page']}
        step = owner.step(payload)
        notes = step.notes
        event = step.model_dump()
        events.append(event)
        if step.action == 'finish':
            break
        if step.action not in OWNER_ACTIONS:
            event['refused'] = 'Not part of this phase.'
        elif step.action == 'ask_facilitator':
            event['facilitator_reply'] = sim.FACILITATOR_REPLY
        else:
            state = driver.send({'cmd': 'act', 'action': step.action, 'text': ''})
            event.update(refused=state.get('refused'), downloaded=state.get('downloaded'))
        history.append({'action': step.action, **({'result': 'Nothing happened.'} if event.get('refused') else {}),
                        **({'browser': 'engineering-brief.json saved to Downloads'} if event.get('downloaded') else {}),
                        **({'facilitator_reply': sim.FACILITATOR_REPLY} if step.action == 'ask_facilitator' else {})})
    record.update(owner_notes=notes, owner_saved_brief=any(e.get('downloaded') for e in events))
    record['teach_back'] = rows = [{'prompt': prompt, 'first_answer_page_hidden': None, 'answer_page_shown': None} for prompt in sim.TEACH_BACK]
    hidden = sim.recall(owner, {'instruction': 'The page is now closed. Answer each question in your own words, '
        'from your notes and memory only. Say so if you do not know.', 'questions': sim.TEACH_BACK, 'your_notes': notes, 'your_actions': history})
    for row, answer in zip(rows, hidden):
        row['first_answer_page_hidden'] = answer
    shown = sim.recall(owner, {'instruction': 'Now you may look at the final page. Answer each question again.',
        'questions': sim.TEACH_BACK, 'final_page': driver.send({'cmd': 'view'})['page']})
    for row, answer in zip(rows, shown):
        row['answer_page_shown'] = answer


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('command', choices=['run'])
    parser.add_argument('--case', choices=sorted(CASES), required=True)
    parser.add_argument('--without-variation', action='store_true', help='answer until the product asks nothing more')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--operator-model', default='claude-haiku-5-5')
    parser.add_argument('--product-model', default='claude-sonnet-5-6')
    args = parser.parse_args(argv)
    os.environ.update(MVC_AGENT='claude', MVC_ENABLE_AGENT='1', MVC_AGENT_MODEL=args.product_model,
                      MVC_AGENT_MAX_CALLS=str(IDEA_ASSESSMENTS), MVC_AGENT_ENV='')
    os.environ.pop('MVC_BACKEND', None)

    def git(*command):
        return subprocess.run(['git', *command], cwd=sim.REPO, capture_output=True, text=True).stdout.strip()
    case = {**CASES[args.case], **({'variation': None} if args.without_variation else {})}
    operator = Operator(args.operator_model)
    owner = sim.ModelParticipant(case['persona'], args.operator_model)
    record = {'started_at_utc': datetime.now(timezone.utc).isoformat(), 'git_head': git('rev-parse', 'HEAD'),
              'git_dirty': bool(git('status', '--porcelain', '--untracked-files=no')),
              'input_hashes': {**sim.input_hashes(), **{name: hashlib.sha256((sim.REPO / name).read_bytes()).hexdigest()
                                                        for name in ('scripts/acceptance_cases.py', CASES_PATH)}},
              'product_model': args.product_model, 'operator_model': args.operator_model, 'persona': sim.PERSONAS[case['persona']],
              'operator_calls': operator.calls, 'owner_calls': owner.calls}
    os.close(os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600))
    try:
        run_case(case, create_app(agents.CodingAgent()), operator, owner, record)
    except BaseException as exc:
        record['stopped'] = f'{type(exc).__name__}: {str(exc)[:500]}'
        raise
    finally:
        record['finished_at_utc'] = datetime.now(timezone.utc).isoformat()
        args.output.write_text(json.dumps(record, ensure_ascii=False, indent=1) + '\n')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
