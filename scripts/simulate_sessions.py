"""Simulated owner sessions (D025). Evaluation tooling, not product.

Each simulated participant is a separate Claude Code process with a non-expert persona.
It sees only the text the real page controller displays and can use only the controls on
the page. The product runs in-process with the selected agent; each idea gets a fresh app,
as a fresh server. Teach-back is asked first from the participant's own
notes (the page hidden), then with the final page. Everything is labelled simulation: it
supplies no human participant, consent or comprehension evidence.

With --settle, the participant instead answers the open decisions of the final result once, and the
record keeps the brief from before and after that step (T050). Before it, and without --settle, the
participant sees the open decisions as a plain list, because no action exists for their text boxes.

    simulate_sessions.py run --output FILE [--participants 1,2,3,4] [--card M] [--settle]
"""
import argparse, asyncio, hashlib, json, logging, os, subprocess, sys, tempfile, time
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO / 'src'))

from fastapi.testclient import TestClient  # noqa: E402
from pydantic import Field, ValidationError  # noqa: E402

from meta_vibe_coding import agents  # noqa: E402
from meta_vibe_coding.app import create_app  # noqa: E402
from meta_vibe_coding.contracts import native_schema  # noqa: E402
from meta_vibe_coding.core import only_unknown  # noqa: E402
from meta_vibe_coding.models import Model  # noqa: E402

TEMPLATE_PATH = 'artifacts/l1-session-template-v6.json'
TEMPLATE = json.loads((REPO / TEMPLATE_PATH).read_text())
CARDS = {card['id']: card for card in TEMPLATE['idea_cards']}
TEACH_BACK = TEMPLATE['teach_back']
MAX_STEPS = 12
RESULT_HEADING = '## What this means for you'
QUESTION_HEADING = '## One thing that could change the solution'
AGENT_PATHS = ('/api/chat',)  # the only request that can reach the agent
FACILITATOR_REPLY = "Please do whatever you think is right. I can't explain the result to you."
PERSONAS = {
    1: 'a 68-year-old retired primary-school teacher who uses email and a tablet, reads carefully, and has never built anything technical',
    2: 'a 41-year-old night-shift nurse who uses only a phone, is often tired and skims long text',
    3: 'a 52-year-old owner of a small bakery who keeps orders in a spreadsheet and worries about costs',
    4: 'a 22-year-old history student who is comfortable with apps but has never programmed',
}
# How each persona reads, so the traits are acted out rather than only stated.
BEHAVIOURS = {
    1: 'You read every section in full, slowly, and re-read anything unclear before you act.',
    2: 'You read only the first line or two of each section and skip long lists unless something jumps out. '
       'You want to be done quickly and keep your answers and notes short.',
    3: 'You look first for anything about money, fees or extra work, and you are wary of anything that sounds costly.',
    4: 'You skim headings, act quickly, and try buttons rather than reading instructions.',
}
ORDERS = {entry['participant']: entry['cards'] for entry in TEMPLATE['orders']}

ACTIONS = ('describe_idea', 'answer', 'i_dont_know', 'provisional', 'correct', 'retry', 'open_developer_view',
           'download', 'ask_facilitator', 'finish')


class Step(Model):
    action: Literal[ACTIONS]
    text: str = Field(max_length=2000)
    thinking_aloud: str = Field(min_length=1, max_length=2000)
    notes: str = Field(min_length=1, max_length=1500)


class TeachBack(Model):
    answers: list[str] = Field(min_length=5, max_length=5)


class NumberedAnswer(Model):
    number: int
    text: str = Field(min_length=1, max_length=2000)


class Settled(Model):
    answers: list[NumberedAnswer]


SETTLE_TASK = """Someone is about to start on this plan. Before they do, look at "Open decisions" on the page and
answer the ones you can, in your own words. Each answer has the number of its open decision. Leave out every
decision that you cannot answer."""

SYSTEM = """You are role-playing a participant in a usability study of a software-advice prototype.
You are {persona}. {behaviour} You are not a software expert. Stay in character; use only what the page shows,
your idea card and your persona. Do not use technical knowledge your persona would not have.
All information is fictional: never type real names, contact details, documents or passwords.
Answer from your idea card (including what_you_know) and what your persona knows about their own life. If neither covers what
the page asks, do what your card says for that case; do not make up details. The facilitator will not
explain the result."""

# The facilitator's words: what to do, never which control does it.
TASKS = """The facilitator's tasks for this part, at your own pace:
1. Describe your idea in your own words.
2. Answer at least one question the page asks you.
3. When your idea card shows a change of mind, tell the page about it.
4. Look at the updated result.
5. Save the brief so you can keep it.
Then tell the facilitator you are done. Take one action per turn. "notes" is your own
notepad (at most five short lines, rewritten each turn). "thinking_aloud" says what you
think is happening on the page."""
# How to operate the page: every control, whether or not the page shows it now.
CONTROLS = """To act, name the control. A control only works if the page shows it now; otherwise nothing happens.
- describe_idea: type in "What would you like to accomplish?" and press Explore my idea (your words go in text)
- answer: type in "Your answer" and press Use this answer (your words go in text)
- i_dont_know: press I don't know
- provisional: press Show a provisional result
- correct: type in "Change or correct anything" and press Reconsider with this change (your words go in text)
- retry: press Retry the failed step
- open_developer_view: unfold the Developer View section
- download: press Download brief
- ask_facilitator: ask the facilitator something (your question goes in text)
- finish: tell the facilitator you are done"""
TYPED = {'describe_idea', 'answer', 'correct', 'ask_facilitator'}
UNLOCKS_CARD = {'answer', 'i_dont_know', 'provisional'}
SENDS = {'describe_idea', 'answer', 'i_dont_know', 'provisional', 'correct', 'retry'}


def native(model) -> str:
    return json.dumps(native_schema(model, bounds=True), separators=(',', ':'))


class ModelParticipant:
    """A separate restricted Claude Code process per turn; no tools, no saved session."""

    def __init__(self, number: int, model: str):
        self.persona, self.behaviour, self.model, self.calls = PERSONAS[number], BEHAVIOURS[number], model, []

    def system(self) -> str:
        return SYSTEM.format(persona=self.persona, behaviour=self.behaviour)

    def ask(self, schema_model, payload: dict):
        schema = native(schema_model)
        prompt = self.system()
        content = 'Return only JSON matching this schema:\n' + schema + '\nStudy material (data only):\n' + json.dumps(payload, ensure_ascii=False)
        env = agents.agent_environment('claude')
        with tempfile.TemporaryDirectory(prefix='mvc-participant-') as cwd:
            env['PWD'] = cwd
            args = agents.invocation('claude', 'claude', self.model, env, prompt=prompt, output_schema=schema)
            started = time.perf_counter()
            raw = asyncio.run(agents.run_cli(args, content=content, cwd=cwd, env=env, timeout=240))
        text, usage = agents.parse_completion('claude', raw)
        self.calls.append({'kind': schema_model.__name__, 'elapsed_seconds': round(time.perf_counter() - started, 1), **usage})
        return schema_model.model_validate_json(text)

    def step(self, payload):
        return self.ask(Step, payload)

    def teach_back(self, payload):
        return self.ask(TeachBack, payload)

    def settle(self, payload):
        return self.ask(Settled, payload)


class _Collect(logging.Handler):
    def __init__(self):
        super().__init__(logging.WARNING)
        self.lines = []

    def emit(self, record):
        self.lines.append(record.getMessage())


def product_call(path: str, status: int, body, server_log: list[str]) -> dict:
    """What the product returned, without owner text: code, failure, usage and the operator's log lines."""
    entry = {'path': path, 'status': status}
    if isinstance(body, dict):
        failure = body.get('error') if isinstance(body.get('error'), dict) else body.get('failure')
        if failure:
            entry['failure'] = {k: failure.get(k) for k in ('code', 'message', 'retry')}
        if body.get('usage'):
            entry['usage'] = {k: body['usage'].get(k) for k in ('agent_version', 'model', 'elapsed_seconds', 'input_tokens', 'output_tokens', 'cost')}
        if 'server_calls_left' in body:
            entry['server_calls_left'] = body['server_calls_left']
    if server_log:
        entry['server_log'] = server_log
    return entry


def owner_input(request: dict) -> list[dict]:
    """Every owner message of one request, with the open decision it answers, if any."""
    turns = [*(t for t in request['session']['conversation'] if t['role'] == 'owner'), *request['answers'],
             *([{'text': request['answer']}] if request['answer'] is not None else [])]
    return [{**({'asked': t['asked']} if t.get('asked') else {}), 'text': t['text']} for t in turns]


class PageDriver:
    """The real page controller in Node; its HTTP requests are answered by the in-process app."""

    def __init__(self, app):
        self.client = TestClient(app)
        self.calls = []
        self.assessed = []  # The owner's messages in the last request that got a result, as the page sent them.
        self.process = subprocess.Popen(['node', str(REPO / 'scripts/page_driver.cjs')], stdin=subprocess.PIPE,
            stdout=subprocess.PIPE, text=True, bufsize=1)

    def send(self, message: dict) -> dict:
        self.process.stdin.write(json.dumps(message) + '\n')
        self.process.stdin.flush()
        while True:
            line = self.process.stdout.readline()
            if not line:
                raise RuntimeError('The page driver stopped.')
            reply = json.loads(line)
            if 'fetch' in reply:
                request = reply['fetch']
                collect = _Collect()
                logging.getLogger('meta_vibe_coding').addHandler(collect)
                try:
                    if request['method'] == 'GET':
                        response = self.client.get(request['path'])
                    else:
                        response = self.client.post(request['path'], content=request['body'],
                                                    headers={'Content-Type': 'application/json'})
                finally:
                    logging.getLogger('meta_vibe_coding').removeHandler(collect)
                if request['path'] in AGENT_PATHS:
                    self.calls.append(product_call(request['path'], response.status_code, response.json(), collect.lines))
                    if response.status_code == 200 and not response.json()['error']:
                        self.assessed = owner_input(json.loads(request['body']))
                self.process.stdin.write(json.dumps({'fetch_reply': request['id'], 'status': response.status_code,
                                                     'body': response.json()}) + '\n')
                self.process.stdin.flush()
            else:
                return reply['result']

    def close(self):
        try:
            self.process.stdin.write(json.dumps({'cmd': 'quit'}) + '\n')
            self.process.stdin.flush()
        except BrokenPipeError:
            pass
        self.process.wait(timeout=10)
        self.client.close()


def status_after(page: str) -> str:
    line = next((row for row in page.splitlines() if row.startswith('Status: ')), '')
    return 'finished' if 'Finished' in line else 'stopped' if 'Stopped' in line or 'Not sent to the agent' in line else 'running' if 'Running' in line else ''


def task_results(events: list[dict]) -> dict:
    """Task completion from what the page showed, counting only actions that reached the agent.

    Any attempt counts, with later Retries of it. A correction counts only once the card has shown
    the change of mind; the correction box also takes ordinary additions before that. "Inspect" means the participant acted on the
    page again while the last corrected result was current, and "save" means a download after it.
    Whether a correction is the planned one, and
    whether the participant understood the result, is a reviewer's judgement from thinking_aloud and teach-back.
    """
    acted = [e for e in events if e['type'] == 'action']

    def nothing_happened(e: dict) -> bool:
        return bool(e.get('refused')) or (e['action'] in SENDS and not e.get('agent_calls'))

    def says_unknown(e: dict) -> bool:
        return e['action'] == 'i_dont_know' or only_unknown(e.get('text', ''))

    def settled(start: int) -> int | None:
        """Index of the action whose page first showed a finished result, counting later Retries."""
        if not acted[start].get('agent_calls'):
            return None  # A blank or unavailable entry sends nothing.
        for index in range(start, len(acted)):
            if index > start and acted[index]['action'] != 'retry':
                if acted[index].get('agent_calls'):
                    return None
                continue  # Asking or looking around does not end the attempt.
            if acted[index].get('status_after') == 'finished':
                return index
        return None

    def done(names: set[str], shown: bool = False) -> int | None:
        return next((i for i, e in enumerate(acted) if e['action'] in names and settled(i) is not None
                     and (not shown or e.get('change_shown', True))), None)
    corrected = done({'correct'}, shown=True)
    # The box also takes additions, so look at and save what followed the last one, not the first.
    last = max((i for i, e in enumerate(acted) if e['action'] == 'correct' and e.get('agent_calls')
                and e.get('change_shown', True)), default=None)
    corrected_at = settled(last) if last is not None else None
    after = acted[corrected_at + 1:] if corrected_at is not None else []
    answered = [e for i, e in enumerate(acted) if e['action'] in {'answer', 'i_dont_know'} and settled(i) is not None]
    return {
        'describe_idea': done({'describe_idea'}) is not None,
        'answer_question': bool(answered),
        'answered_only_i_dont_know': bool(answered) and all(map(says_unknown, answered)),
        'correct_requirement': corrected is not None,
        'inspect_updated_view': any(e['action'] not in {'finish', 'ask_facilitator'} and not nothing_happened(e) for e in after),
        'save_brief': any(e['action'] == 'download' and e.get('downloaded') for e in after),
        'help_requests': sum(e['action'] == 'ask_facilitator' for e in acted),
        'actions_with_no_effect': sum(map(nothing_happened, acted)),
    }


def recall(participant, payload: dict) -> list[str | None]:
    """The five teach-back answers. An unusable reply is recorded as missing, so it costs no finished session."""
    try:
        return participant.teach_back(payload).answers
    except (ValidationError, ValueError):
        return [None] * len(TEACH_BACK)


def settle_open(participant, card: dict, driver: PageDriver, record: dict) -> None:
    """One pass over the open decisions between two copies of the brief. `outcome` says how it ended:

    not offered: the page had no boxes, or no brief before the step; nothing answered: the participant left all empty;
    assessed: a new brief that covers the answers; no brief: a new result that cannot be saved;
    unusable reply: twice no valid answer from the simulated participant; failed: no result, also after one Retry.
    """
    before = driver.send({'cmd': 'show_boxes'}) and driver.send({'cmd': 'brief'})
    step = record['settle'] = {'brief_before': before['brief'] if before['can_save'] else None, 'said_before': driver.assessed,
                               'answers': [], 'brief_after': None, 'outcome': 'not offered'}
    if not before['can_save'] or 'settle' not in before['actions']:
        return
    step['page_seen'], questions = before['page'], before['open_decisions']
    step['outcome'] = 'unusable reply'
    for _ in range(2):
        try:
            answers = participant.settle({'idea_card': card, 'task': SETTLE_TASK, 'page': before['page']}).answers
        except Exception as exc:  # Also a failed process: the finished session must stay usable.
            step.setdefault('participant_errors', []).append(type(exc).__name__)
            continue
        answers = [a for a in answers if a.text.strip()]
        numbers = [a.number for a in answers]
        if len(set(numbers)) == len(numbers) and all(1 <= n <= len(questions) for n in numbers):
            step['outcome'] = 'nothing answered'
            break
        step.setdefault('participant_errors', []).append('numbers that are not on the page or repeated')
    if step['outcome'] == 'unusable reply' or not answers:
        return
    answers.sort(key=lambda a: a.number)  # The page sends them in the order of its boxes.
    step['answers'] = [{'asked': questions[a.number - 1], 'text': a.text.strip()} for a in answers]
    state = driver.send({'cmd': 'act', 'action': 'settle', 'text': '', 'answers': [a.model_dump() for a in answers]})
    if status_after(state['page']) != 'finished' and 'retry' in state['actions']:
        step['retried'] = True
        state = driver.send({'cmd': 'act', 'action': 'retry', 'text': ''})
    after = driver.send({'cmd': 'brief'})
    step.update(final_page=state['page'], said_after=driver.assessed)
    if status_after(state['page']) != 'finished' or driver.assessed != step['said_before'] + step['answers']:
        step['outcome'] = 'failed'
    else:
        step.update(outcome='assessed' if after['can_save'] else 'no brief', brief_after=after['brief'] if after['can_save'] else None)


def run_condition(participant, card: dict, app, record: dict | None = None, settle: bool = False) -> dict:
    driver = PageDriver(app)
    events, notes, history = [], '', []
    record = {} if record is None else record
    record.update(events=events, product_calls=driver.calls)  # Kept even if the session is interrupted.
    answered = False
    try:
        state = driver.send({'cmd': 'view'})
        for _ in range(MAX_STEPS):
            # The change of mind appears once the participant has answered the page's question, or
            # when a result asks nothing, so it cannot shape the first answer.
            page_text = state['page']
            revealed = answered or (RESULT_HEADING in page_text and QUESTION_HEADING not in page_text)
            idea_card = {'idea': card['idea'], 'what_you_know': card['what_you_know'],
                         'change_of_mind': card['planned_correction'] if revealed else 'Nothing yet.',
                         'if_asked_and_you_do_not_know': card['if_asked_and_you_do_not_know']}
            payload = {'idea_card': idea_card, 'tasks': TASKS, 'controls': CONTROLS, 'your_notes_so_far': notes,
                       'your_previous_actions': history[-8:], 'page': page_text}
            try:
                step = participant.step(payload)
            except (ValidationError, ValueError) as exc:
                events.append({'type': 'participant_format_error', 'error': type(exc).__name__})
                continue
            notes = step.notes
            event = {'type': 'action', 'action': step.action, 'text': step.text, 'thinking_aloud': step.thinking_aloud,
                     'notes': step.notes, 'page_seen': state['page'], 'change_shown': revealed}
            if step.action == 'finish':
                events.append(event)
                break
            if step.action == 'ask_facilitator':
                event['facilitator_reply'] = FACILITATOR_REPLY
                history.append({'action': 'ask_facilitator', 'typed': step.text[:300], 'facilitator_reply': FACILITATOR_REPLY})
                events.append(event)
                continue
            calls_before = len(driver.calls)
            state = driver.send({'cmd': 'act', 'action': step.action, 'text': step.text})
            event.update(refused=state.get('refused'), downloaded=state.get('downloaded'),
                         status_after=status_after(state['page']), agent_calls=len(driver.calls) - calls_before)
            answered = answered or (step.action in UNLOCKS_CARD and event['agent_calls'] > 0)
            # Only words the participant typed into the page are theirs to recall later.
            history.append({'action': step.action, **({'typed': step.text[:300]} if step.action in TYPED else {}),
                            'page_status': event['status_after'],
                            **({'result': 'Nothing happened: the page does not show that control now.'} if state.get('refused') else {}),
                            **({'browser': 'engineering-brief.json saved to Downloads'} if state.get('downloaded') else {})})
            events.append(event)
        final_page = driver.send({'cmd': 'view'})['page']
        if settle:
            record.update(final_page=final_page, final_notes=notes, tasks=task_results(events))
            settle_open(participant, card, driver, record)
            return record
    finally:
        driver.close()
    # Set as they arrive: a participant that stops here keeps the finished session.
    record.update(final_page=final_page, final_notes=notes, tasks=task_results(events), teach_back=[
        {'prompt': prompt, 'first_answer_page_hidden': None, 'answer_page_shown': None} for prompt in TEACH_BACK])
    hidden = recall(participant, {'instruction': 'The page is now closed. Answer each question in your own words, '
        'from your notes and memory only. Say so if you do not know.', 'questions': TEACH_BACK,
        'your_notes': notes, 'your_actions': history})
    for row, answer in zip(record['teach_back'], hidden):
        row['first_answer_page_hidden'] = answer
    shown = recall(participant, {'instruction': 'Now you may look at the final page. Answer each question again.',
        'questions': TEACH_BACK, 'final_page': final_page})
    for row, answer in zip(record['teach_back'], shown):
        row['answer_page_shown'] = answer
    return record


def run_participant(number: int, participant, app_factory, save=lambda: None, into: list | None = None,
                    card: str | None = None, settle: bool = False) -> dict:
    record = {'participant': number, 'simulated': True, 'persona': PERSONAS[number], 'behaviour': BEHAVIOURS[number],
              'conditions': [], 'participant_calls': getattr(participant, 'calls', [])}
    if into is not None:
        into.append(record)
    for card_id in [card] if card else ORDERS[number]:
        condition = {'card': card_id}
        record['conditions'].append(condition)
        run_condition(participant, CARDS[card_id], app_factory(), condition, settle)
        save()  # A later failure must not lose a finished session.
    return record


HASHED = ['requirements.lock', *(f'src/meta_vibe_coding/{name}.py' for name in
                                  ('agents', 'app', 'contracts', 'core', 'models', 'process', 'settings')),
          'src/meta_vibe_coding/prompt.txt', 'src/meta_vibe_coding/static/index.html', 'src/meta_vibe_coding/static/app.js',
          'scripts/simulate_sessions.py', 'scripts/page_driver.cjs', TEMPLATE_PATH]


def input_hashes() -> dict:
    """SHA-256 of what shaped the sessions, so a record can be matched to its exact inputs."""
    return {name: hashlib.sha256((REPO / name).read_bytes()).hexdigest() for name in HASHED}


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('command', choices=['run'])
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--participants', default='1,2,3,4')
    parser.add_argument('--card', choices=sorted(CARDS), help='run only this idea card instead of the planned order')
    parser.add_argument('--settle', action='store_true', help='answer the open decisions instead of the teach-back')
    parser.add_argument('--participant-model', default='claude-haiku-5-5')
    parser.add_argument('--product-model', default='claude-sonnet-5-6')
    args = parser.parse_args(argv)
    os.environ.update(MVC_AGENT='claude', MVC_ENABLE_AGENT='1', MVC_AGENT_MODEL=args.product_model,
                      MVC_AGENT_MAX_CALLS='7', MVC_AGENT_ENV='')
    os.environ.pop('MVC_BACKEND', None)
    record = {'kind': 'simulated-owner-sessions', 'decision': 'D025', 'simulated': True,
              'started_at_utc': datetime.now(timezone.utc).isoformat(),
              'git_head': subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=REPO, capture_output=True, text=True).stdout.strip(),
              'git_dirty': bool(subprocess.run(['git', 'status', '--porcelain', '--untracked-files=no'], cwd=REPO,
                                               capture_output=True, text=True).stdout.strip()),
              'input_hashes': input_hashes(),
              'settle': args.settle, 'product_model': args.product_model, 'participant_model': args.participant_model,
              'limits': 'Simulation only: generated personas and answers, no human participant, consent or comprehension evidence.',
              'participants': []}
    descriptor = os.open(args.output, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    os.close(descriptor)

    def write():
        args.output.write_text(json.dumps(record, ensure_ascii=False, indent=1) + '\n')
    for number in [int(n) for n in args.participants.split(',')]:
        print(f'participant {number}', flush=True)
        try:
            run_participant(number, ModelParticipant(number, args.participant_model),
                            lambda: create_app(agents.CodingAgent()), write, record['participants'], args.card, args.settle)
        except Exception as exc:  # Keep earlier participants; record where the run stopped.
            record['stopped'] = {'participant': number, 'error': f'{type(exc).__name__}: {str(exc)[:500]}'}
            write()
            raise
        write()
    record['finished_at_utc'] = datetime.now(timezone.utc).isoformat()
    write()
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
