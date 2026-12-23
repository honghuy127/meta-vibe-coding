"""T054: one message in one conversation. run.py CARD MESSAGE_FILE. At most 8 calls for each card, no retries."""
import hashlib, html, json, re, subprocess, sys, time, uuid
from pathlib import Path
REPO, HERE = Path('<repository>'), Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / 'src'))
from meta_vibe_coding import agents
AGENT = {'R': 'claude', 'T': 'codex'}
SANDBOX = json.dumps({'sandbox': {'enabled': True, 'failIfUnavailable': True, 'autoAllowBashIfSandboxed': True, 'allowUnsandboxedCommands': False,
    'network': {'allowedDomains': [], 'allowLocalBinding': True}, 'filesystem': {'denyRead': [str(REPO), str(HERE / 'hidden')]}}})
CLAUDE = ['claude', '-p', '--setting-sources', '', '--disable-slash-commands', '--strict-mcp-config', '--settings', SANDBOX, '--tools', 'Read,Write,Edit,Glob,Grep,Bash',
          '--permission-mode', 'acceptEdits', '--output-format', 'stream-json', '--verbose', '--model', 'claude-sonnet-5-6']
CODEX = ['--json', '--ignore-user-config', '--skip-git-repo-check', '-m', 'gpt-6.3-astra', '-c', 'sandbox_mode="workspace-write"',
         '-c', 'sandbox_workspace_write.exclude_slash_tmp=true', '-c', 'sandbox_workspace_write.exclude_tmpdir_env_var=true',
         '-c', 'sandbox_workspace_write.network_access=false', '-c', 'web_search="disabled"', '-c', 'project_doc_max_bytes=0', '-c', 'model_reasoning_effort="high"']
def files(folder): return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.rglob('*')) if p.is_file()}
card, text = sys.argv[1], Path(sys.argv[2]).read_text().strip()
agent, folder, log = AGENT[card], HERE / 'folders' / card, HERE / f'{card}.json'
if log.exists(): record = json.loads(log.read_text())
else:
    words = html.unescape(re.search(r'<pre id="handover-words">([\s\S]*?)</pre>', (REPO / 'src/meta_vibe_coding/static/index.html').read_text())[1])
    assert text == words.strip(), 'The first message is the words from the page.'
    record = {'card': card, 'agent': agent, 'turns': []}
assert len(record['turns']) < 8, 'No call left.'
session = record.get('session')
if agent == 'claude': args = [*CLAUDE, *(['--resume', session] if session else ['--session-id', str(uuid.uuid4())])]
else: args = ['codex', 'exec', *(['resume', session] if session else []), *CODEX, '-']
env = agents.agent_environment(agent); env['PWD'] = str(folder)
before, started = files(folder), time.perf_counter()
done = subprocess.run(args, input=text, capture_output=True, text=True, cwd=folder, env=env, timeout=1700)
turn = {'sent': text, 'exit': done.returncode, 'elapsed_seconds': round(time.perf_counter() - started, 1), 'files_before': before}
events = [json.loads(l) for l in done.stdout.splitlines() if l.strip().startswith('{')]
if agent == 'claude':
    end = next((e for e in reversed(events) if e.get('type') == 'result'), {})
    uses = [b for e in events if e.get('type') == 'assistant' for b in e['message']['content'] if b.get('type') == 'tool_use']
    turn.update(reply=end.get('result'), cost=end.get('total_cost_usd'), denied=end.get('permission_denials'),
                tools=[{'name': b['name'], 'input': b['input'].get('command') or b['input'].get('file_path') or b['input'].get('pattern')} for b in uses])
    record['session'] = end.get('session_id') or session
else:
    items = [e['item'] for e in events if e.get('type') == 'item.completed']
    turn.update(reply='\n\n'.join(i['text'] for i in items if i.get('type') == 'agent_message'), completed=bool(events) and events[-1].get('type') == 'turn.completed',
                tools=[{'name': i['type'], 'input': i.get('command') or [c.get('path') for c in i.get('changes', [])]} for i in items if i.get('type') in ('command_execution', 'file_change')])
    record['session'] = session or next((e['thread_id'] for e in events if e.get('type') == 'thread.started'), None)
if done.returncode: turn['stderr'] = done.stderr[-600:]
turn['files_after'] = files(folder); record['turns'].append(turn)
log.write_text(json.dumps(record, ensure_ascii=False, indent=1) + '\n')
print(f"#### {card} turn {len(record['turns'])} exit={turn['exit']} {turn['elapsed_seconds']}s cost={turn.get('cost')} denied={turn.get('denied')}\nchanged: {[k for k in {**before, **turn['files_after']} if before.get(k) != turn['files_after'].get(k)]}\ntools: {json.dumps(turn['tools'], ensure_ascii=False)[:1500]}\n\n{turn['reply']}\n{turn.get('stderr','')}")
