"""T058. run.py build CARD MESSAGE_FILE: one message to the building agent. run.py check ROUND: both agents check a copy of both tools. No retries.
run-again.py: only the two Codex checks of round 2 that the usage limit of the account cut off."""
import hashlib, json, shutil, subprocess, sys, tempfile, time, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
REPO, HERE = Path.cwd(), Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / 'src'))
from meta_vibe_coding import agents
BUILDER, LIMIT = {'Q': 'claude', 'S': 'codex'}, {'build': 11, 'check': 2}  # build: 8 to build, 2 to correct, 1 to go back
HIDE = [str(REPO), *[str(HERE.parent / t) for t in ('t053', 't054', 't055', 't056')], *[str(HERE / d) for d in ('hidden', 'review', 'logs', 'checks')]]
SANDBOX = json.dumps({'sandbox': {'enabled': True, 'failIfUnavailable': True, 'autoAllowBashIfSandboxed': True, 'allowUnsandboxedCommands': False,
    'network': {'allowedDomains': [], 'allowLocalBinding': True}, 'filesystem': {'denyRead': HIDE}}})
CLAUDE = ['claude', '-p', '--setting-sources', '', '--disable-slash-commands', '--strict-mcp-config', '--settings', SANDBOX, '--tools', 'Read,Write,Edit,Glob,Grep,Bash',
          '--permission-mode', 'acceptEdits', '--output-format', 'stream-json', '--verbose', '--model', 'claude-sonnet-5-6']
CODEX = ['--json', '--ignore-user-config', '--skip-git-repo-check', '-m', 'gpt-6.3-astra', '-c', 'sandbox_mode="workspace-write"',
         '-c', 'sandbox_workspace_write.exclude_slash_tmp=true', '-c', 'sandbox_workspace_write.exclude_tmpdir_env_var=true',
         '-c', 'sandbox_workspace_write.network_access=false', '-c', 'web_search="disabled"', '-c', 'project_doc_max_bytes=0', '-c', 'model_reasoning_effort="high"']
def files(folder): return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.rglob('*')) if p.is_file()}
def call(agent, folder, text, session=None):
    if agent == 'claude': args = [*CLAUDE, *(['--resume', session] if session else ['--session-id', str(uuid.uuid4())])]
    else: args = ['codex', 'exec', *(['resume', session] if session else []), *CODEX, '-']
    env = agents.agent_environment(agent); env['PWD'] = str(folder); before, started = files(folder), time.perf_counter()
    turn = {'agent': agent, 'sent': text, 'files_before': before}
    try: done = subprocess.run(args, input=text, capture_output=True, text=True, cwd=folder, env=env, timeout=1700)
    except subprocess.TimeoutExpired: return {**turn, 'exit': 'timeout', 'reply': None, 'tools': [], 'files_after': files(folder)}, session
    turn.update(exit=done.returncode, elapsed_seconds=round(time.perf_counter() - started, 1))
    events = [json.loads(l) for l in done.stdout.splitlines() if l.strip().startswith('{')]
    if agent == 'claude':
        end = next((e for e in reversed(events) if e.get('type') == 'result'), {})
        uses = [b for e in events if e.get('type') == 'assistant' for b in e['message']['content'] if b.get('type') == 'tool_use']
        turn.update(reply=end.get('result'), cost=end.get('total_cost_usd'), denied=[d['tool_input'] for d in end.get('permission_denials') or []],
                    tools=[b['input'].get('command') or b['name'] + ' ' + str(b['input'].get('file_path') or b['input'].get('pattern')) for b in uses]); session = end.get('session_id') or session
    else:
        items = [e['item'] for e in events if e.get('type') == 'item.completed']; said = [i['text'] for i in items if i.get('type') == 'agent_message']
        turn.update(reply=said[-1] if said else None, said_before=said[:-1], tools=[i.get('command') or str([c.get('path') for c in i.get('changes', [])]) for i in items if i.get('type') in ('command_execution', 'file_change')])
        session = session or next((e['thread_id'] for e in events if e.get('type') == 'thread.started'), None)
    if done.returncode: turn['stderr'] = done.stderr[-600:]
    turn['files_after'] = files(folder); return turn, session
def show(name, t):
    a, b = t['files_before'], t['files_after']
    print(f"#### {name} {t['agent']} exit={t['exit']} {t.get('elapsed_seconds')}s cost={t.get('cost')} denied={len(t.get('denied') or [])} commands={len(t['tools'])}\nchanged: {[k for k in {**a, **b} if a.get(k) != b.get(k)][:40]}\n\n{t['reply']}\n{t.get('stderr', '')}", flush=True)
(HERE / 'logs').mkdir(exist_ok=True)
if sys.argv[1] == 'build':
    card, text = sys.argv[2], Path(sys.argv[3]).read_text().strip(); log = HERE / 'logs' / f'{card}.json'
    record = json.loads(log.read_text()) if log.exists() else {'card': card, 'turns': []}
    if not record['turns']: assert text == (HERE / 'words-build.txt').read_text().strip()
    assert len(record['turns']) < LIMIT['build'], 'No call left.'
    turn, record['session'] = call(BUILDER[card], HERE / 'folders' / card, text, record.get('session'))
    record['turns'].append(turn); log.write_text(json.dumps(record, ensure_ascii=False, indent=1) + '\n'); show(f"{card} turn {len(record['turns'])}", turn)
else:
    number = sys.argv[2]; log = HERE / 'logs' / f'check-{number}-codex-again.json'; assert number in '12' and not log.exists(), 'This round has been run.'
    def one(job):
        card, agent = job; folder = Path(tempfile.mkdtemp(prefix='check-', dir=HERE.parent)) / 'tool'; shutil.copytree(HERE / 'checks' / number / card, folder)
        turn, _ = call(agent, folder, (HERE / 'words-check.txt').read_text().strip()); turn.update(card=card, folder=str(folder)); show(f'check {number} {card}', turn); return turn
    with ThreadPoolExecutor(4) as pool: turns = list(pool.map(one, [(c, a) for c in 'QS' for a in ('codex',)]))
    log.write_text(json.dumps(turns, ensure_ascii=False, indent=1) + '\n')
