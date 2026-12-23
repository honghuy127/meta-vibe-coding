"""T066. run.py AGENT CONVERSATION FILE [SOURCE]: one message. SOURCE holds the folders with which a new conversation starts. At most three each, no retries."""
import hashlib, json, os, shutil, subprocess, sys, tempfile, time, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
REPO, HERE = Path('REPO'), Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / 'src'))
from meta_vibe_coding import agents
HIDE = [str(REPO), str(HERE)]
SANDBOX = json.dumps({'sandbox': {'enabled': True, 'failIfUnavailable': True, 'autoAllowBashIfSandboxed': True, 'allowUnsandboxedCommands': False,
    'network': {'allowedDomains': [], 'allowLocalBinding': True}, 'filesystem': {'denyRead': HIDE}}})
CLAUDE = ['claude', '-p', '--setting-sources', '', '--disable-slash-commands', '--strict-mcp-config', '--settings', SANDBOX, '--tools', 'Read,Write,Edit,Glob,Grep,Bash',
          '--permission-mode', 'acceptEdits', '--output-format', 'stream-json', '--verbose', '--model', 'claude-sonnet-5-6']
CODEX = ['--json', '--ignore-user-config', '--skip-git-repo-check', '-m', 'gpt-6.3-astra', '-c', 'sandbox_mode="workspace-write"', '-c', 'approval_policy="never"',
         '-c', 'sandbox_workspace_write.exclude_slash_tmp=true', '-c', 'sandbox_workspace_write.exclude_tmpdir_env_var=true',
         '-c', 'sandbox_workspace_write.network_access=false', '-c', 'web_search="disabled"', '-c', 'project_doc_max_bytes=0', '-c', 'model_reasoning_effort="high"']
def files(folder): return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.rglob('*')) if p.is_file()}
def call(agent, folder, text, session=None):
    if agent == 'claude': args = [*CLAUDE, '--add-dir', str(folder.parent), *(['--resume', session] if session else ['--session-id', str(uuid.uuid4())])]
    else: args = ['codex', 'exec', *(['resume', session] if session else []), *CODEX, '-c', f'sandbox_workspace_write.writable_roots={json.dumps([str(folder.parent)])}', '-']
    env = agents.agent_environment(agent); env['PWD'] = str(folder); before, started = files(folder.parent), time.perf_counter()
    turn = {'agent': agent, 'sent': text, 'files_before': before}
    try: done = subprocess.run(args, input=text, capture_output=True, text=True, cwd=folder, env=env, timeout=1700)
    except subprocess.TimeoutExpired: return {**turn, 'exit': 'timeout', 'reply': None, 'tools': [], 'files_after': files(folder.parent)}, session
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
    turn['files_after'] = files(folder.parent); return turn, session
def show(name, t):
    a, b = t['files_before'], t['files_after']
    print(f"#### {name} {t['agent']} exit={t['exit']} {t.get('elapsed_seconds')}s cost={t.get('cost')} denied={len(t.get('denied') or [])} commands={len(t['tools'])}\nchanged: {[k for k in {**a, **b} if a.get(k) != b.get(k)][:40]}\n\n{t['reply']}\n{t.get('stderr', '')}", flush=True)
agent, conv, name = sys.argv[1:4]; tool = conv.split('-')[0]; text = (HERE / 'messages' / name).read_text().strip(); (HERE / 'logs').mkdir(exist_ok=True); log = HERE / 'logs' / f'{conv}.json'
FOLDER = {'contest': 'Harvest', 'weaving': 'Weaving'}[tool]
if log.exists(): record = json.loads(log.read_text())
else: top = Path(tempfile.mkdtemp(prefix='own-', dir=HERE.parent)); shutil.copytree(sys.argv[4], top, dirs_exist_ok=True, symlinks=True); record = {'conversation': conv, 'agent': agent, 'folder': str(top / FOLDER), 'turns': []}
assert len(record['turns']) < 3 and record['agent'] == agent, 'No call left.'
busy = HERE.parent / f'busy-{conv}'; busy.touch(); time.sleep(4); os.chmod(HERE, 0)  # no agent can read the plan or the other conversations
folder = Path(record['folder']); turn, record['session'] = call(agent, folder, text, record.get('session')); busy.unlink(); os.chmod(HERE, 0o700); shutil.copytree(folder.parent, HERE / 'after' / f"{conv}-{len(record['turns']) + 1}", symlinks=True)
record['turns'].append(turn); log.write_text(json.dumps(record, ensure_ascii=False, indent=1) + '\n'); turn['sent'] = ''; show(f"{conv} turn {len(record['turns'])}", turn)
if list(HERE.parent.glob('busy-*')): os.chmod(HERE, 0)
