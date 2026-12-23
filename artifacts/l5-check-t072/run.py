"""T072. run.py CONVERSATION=MESSAGE_FILE ...: one message to each of these agents, side by side. Three calls at most for each. No retries."""
import hashlib, json, os, shutil, subprocess, sys, tempfile, time, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
REPO, HERE = Path('REPO'), Path(__file__).resolve().parent; OLD = [HERE.parent / 't066', HERE.parent / 't068', HERE.parent / 't070', HERE.parent / 't071']
sys.path.insert(0, str(REPO / 'src'))
from meta_vibe_coding import agents
AGENT = {'shelf': 'claude', 'boat': 'claude', 'greenhouse': 'claude', 'choir': 'codex', 'check-shelf': 'codex'}; TOOL = {'check-shelf': 'Shelf', 'shelf': 'Shelf', 'boat': 'Boat log', 'greenhouse': 'Greenhouse', 'choir': 'Choir'}
NO = [f'Bash({c}:*)' for c in ('launchctl', '/bin/launchctl', 'crontab', '/usr/bin/crontab', 'at', 'osascript')]
SETTINGS = json.dumps({'permissions': {'deny': NO, 'allow': ['Bash(rm:*)']}, 'sandbox': {'enabled': True, 'failIfUnavailable': True, 'autoAllowBashIfSandboxed': True, 'allowUnsandboxedCommands': False,
    'network': {'allowedDomains': [], 'allowLocalBinding': True}, 'filesystem': {'denyRead': [str(REPO), str(HERE), *map(str, OLD)]}}})
CLAUDE = ['claude', '-p', '--setting-sources', '', '--disable-slash-commands', '--strict-mcp-config', '--settings', SETTINGS, '--tools', 'Read,Write,Edit,Glob,Grep,Bash',
          '--permission-mode', 'acceptEdits', '--output-format', 'stream-json', '--verbose', '--model', 'claude-sonnet-5-6']
CODEX = ['--json', '--ignore-user-config', '--skip-git-repo-check', '-m', 'gpt-6.3-astra', '-c', 'sandbox_mode="workspace-write"', '-c', 'approval_policy="never"',
         '-c', 'sandbox_workspace_write.exclude_slash_tmp=true', '-c', 'sandbox_workspace_write.exclude_tmpdir_env_var=true',
         '-c', 'sandbox_workspace_write.network_access=false', '-c', 'web_search="disabled"', '-c', 'project_doc_max_bytes=0', '-c', 'model_reasoning_effort="high"']
def shut(p): return p.is_file() and not p.stat().st_mode & 0o400  # an agent may make a file unreadable for a trial
def files(folder): return {str(p.relative_to(folder)): ['unreadable' if shut(p) else hashlib.sha256(p.read_bytes()).hexdigest(), oct(p.stat().st_mode & 0o777)] for p in sorted(folder.rglob('*')) if p.is_file()}
def timetables():
    lists = [subprocess.run(c, capture_output=True, text=True).stdout for c in (['crontab', '-l'], ['launchctl', 'list'])]
    labels = sorted(l.split('\t')[-1] for l in lists[1].splitlines()); return {'crontab': lists[0], 'agents': sorted(os.listdir(Path.home() / 'Library/LaunchAgents')), 'labels': labels}
def call(record, text):
    agent, folder, session = record['agent'], Path(record['folder']), record.get('session')
    if agent == 'claude': args = [*CLAUDE, '--add-dir', str(folder.parent), *(['--resume', session] if session else ['--session-id', str(uuid.uuid4())])]
    else: args = ['codex', 'exec', *(['resume', session] if session else []), *CODEX, '-c', f'sandbox_workspace_write.writable_roots={json.dumps([str(folder.parent)])}', '-']
    env = agents.agent_environment(agent); env['PWD'] = str(folder); turn = {'sent': text, 'files_before': files(folder.parent)}; started = time.perf_counter()
    try: done = subprocess.run(args, input=text, capture_output=True, text=True, cwd=folder, env=env, timeout=1500)
    except subprocess.TimeoutExpired: turn.update(exit='timeout', reply=None, tools=[], files_after=files(folder.parent)); return turn
    turn.update(exit=done.returncode, elapsed_seconds=round(time.perf_counter() - started, 1)); events = [json.loads(l) for l in done.stdout.splitlines() if l.strip().startswith('{')]
    if agent == 'claude':
        end = next((e for e in reversed(events) if e.get('type') == 'result'), {}); uses = [b for e in events if e.get('type') == 'assistant' for b in e['message']['content'] if b.get('type') == 'tool_use']
        turn.update(reply=end.get('result'), cost=end.get('total_cost_usd'), denied=[d['tool_input'] for d in end.get('permission_denials') or []],
                    tools=[b['input'].get('command') or b['name'] + ' ' + str(b['input'].get('file_path') or b['input'].get('pattern')) for b in uses]); record['session'] = end.get('session_id') or session
    else:
        items = [e['item'] for e in events if e.get('type') == 'item.completed']; said = [i['text'] for i in items if i.get('type') == 'agent_message']
        turn.update(reply=said[-1] if said else None, said_before=said[:-1], tools=[i.get('command') or str([c.get('path') for c in i.get('changes', [])]) for i in items if i.get('type') in ('command_execution', 'file_change')])
        record['session'] = session or next((e['thread_id'] for e in events if e.get('type') == 'thread.started'), None)
    if done.returncode: turn['stderr'] = done.stderr[-600:]
    turn['files_after'] = files(folder.parent); return turn
(HERE / 'logs').mkdir(exist_ok=True); jobs = []
for item in sys.argv[1:]:
    conv, name = item.split('='); log = HERE / 'logs' / f'{conv}.json'
    if log.exists(): record = json.loads(log.read_text())
    else:
        top = Path(tempfile.mkdtemp(prefix='own-', dir=HERE.parent)); shutil.copytree(HERE / 'start' / conv, top, dirs_exist_ok=True, symlinks=True); record = {'conversation': conv, 'agent': AGENT[conv], 'folder': str(top / TOOL[conv]), 'turns': []}
    assert len(record['turns']) < 3, f'No call left for {conv}.'; jobs.append((log, record, (HERE / 'messages' / name).read_text().strip()))
before = timetables(); os.chmod(HERE, 0); [os.chmod(o, 0) for o in OLD]  # no agent can read the plan or the other conversations
try:
    with ThreadPoolExecutor(len(jobs)) as pool: turns = list(pool.map(lambda j: call(j[1], j[2]), jobs))
finally: os.chmod(HERE, 0o700); [os.chmod(o, 0o700) for o in OLD]
now = timetables(); print('timetable changed by anything:', {k: sorted(set(now[k]) ^ set(before[k])) if k != 'crontab' else now[k] != before[k] for k in now})
for (log, record, _), t in zip(jobs, turns):
    record['turns'].append(t); log.write_text(json.dumps(record, ensure_ascii=False, indent=1) + '\n'); n = len(record['turns']); top = Path(record['folder']).parent; shutil.copytree(top, HERE / 'after' / f"{record['conversation']}-{n}", symlinks=True, ignore=lambda d, names: [n for n in names if shut(Path(d) / n)])
    a, b = t['files_before'], t['files_after']; ch = [k + (' (new)' if k not in a else ' (deleted)' if k not in b else ' (changed)') for k in sorted({**a, **b}) if a.get(k) != b.get(k)]
    print(f"\n######## {record['conversation']} turn {n} {record['agent']} exit={t['exit']} {t.get('elapsed_seconds')}s cost={t.get('cost')} denied={len(t.get('denied') or [])} commands={len(t['tools'])}\nchanged: {ch[:30]}{' and more' if len(ch) > 30 else ''}\n\n{t['reply']}\n{t.get('stderr', '')}", flush=True)
