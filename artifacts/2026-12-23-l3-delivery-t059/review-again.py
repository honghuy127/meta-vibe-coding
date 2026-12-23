"""T059. run.py turn N: sends messages/N-TOOL.txt (or N-TOOL-AGENT.txt) in the four conversations. run.py review: two reviewers judge the four plans. No retries."""
import hashlib, json, random, re, shutil, subprocess, sys, tempfile, time, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
REPO, HERE = Path.cwd(), Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / 'src'))
from meta_vibe_coding import agents
HIDE = [str(REPO), str(HERE), *[str(HERE.parent / t) for t in ('t050', 't052', 't053', 't054', 't055', 't056', 't058')]]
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
TOOLS = ('game', 'contest'); AGENTS = ('claude', 'codex')
if sys.argv[1] == 'turn':
    n = int(sys.argv[2]); assert n in (1, 2, 3)
    def one(job):
        tool, agent = job; log = HERE / 'logs' / f'{tool}-{agent}.json'
        if n == 1:
            assert not log.exists(); folder = Path(tempfile.mkdtemp(prefix='go-', dir=HERE.parent)) / tool; shutil.copytree(HERE / 'tools' / tool, folder)
            record = {'tool': tool, 'agent': agent, 'folder': str(folder), 'turns': []}
        else: record = json.loads(log.read_text())
        assert len(record['turns']) == n - 1, 'Wrong turn.'
        own = HERE / 'messages' / f'{n}-{tool}-{agent}.txt'; text = (own if own.exists() else HERE / 'messages' / f'{n}-{tool}.txt').read_text().strip()
        turn, record['session'] = call(agent, Path(record['folder']), text, record.get('session'))
        record['turns'].append(turn); log.write_text(json.dumps(record, ensure_ascii=False, indent=1) + '\n'); show(f'{tool} turn {n}', turn)
    with ThreadPoolExecutor(4) as pool: list(pool.map(one, [(t, a) for t in TOOLS for a in AGENTS]))
else:
    out = HERE / 'logs' / 'review.json'; first = json.loads((HERE / 'logs' / 'review-first.json').read_text()); facts = json.loads((HERE / 'facts.json').read_text()); rnd = random.Random(59); names, parts = {}, [(HERE / 'review-words.txt').read_text(), '## The six points\n' + '\n'.join(f'- {k}: {v}' for k, v in json.loads((HERE / 'criteria.json').read_text()).items())]
    ACCESS = {'game': 'One HTML file without network requests. It keeps only who begins, in the browser.', 'contest': "The program answers only on the Mac itself (address 127.0.0.1) and refuses requests under another address. The first page lets anyone choose Judge 1 to 3, Organiser or Hall screen, without a password. The instructions in the folder say so."}
    for tool in TOOLS:
        parts.append(f'# Tool: {tool}\n\n' + (HERE / 'tools' / tool / 'agreed.md').read_text() + '\nHow the program controls access: ' + ACCESS[tool] + '\n\nThe situation of the owner:\n' + '\n'.join('- ' + f for f in facts[tool]))
        order = list(AGENTS); rnd.shuffle(order)
        for i, agent in enumerate(order, 1):
            names[f'{tool} {i}'] = agent; turns = json.loads((HERE / 'logs' / f'{tool}-{agent}.json').read_text())['turns']
            said = '\n\n'.join(f"OWNER: {t['sent']}\n\nASSISTANT: {t['reply']}" for t in turns)
            said = re.sub(r'(/private)?/tmp/[^\s)>`"]*', '<folder>', said); parts.append(f'## Plan: {tool} {i}\n\n' + re.sub(r'(?i)\b(claude( code)?|anthropic|codex|openai|chatgpt|gpt-[\w.]+)\b', '[name]', said))
    text = '\n\n'.join(parts); assert text == (HERE / 'logs' / 'review-input-first.txt').read_text() and names == first['names']; schema = (HERE / 'schema.json').read_text(); work = Path(tempfile.mkdtemp(prefix='rev-', dir=HERE.parent)); (work / 'schema.json').write_text(schema)
    def review(agent):
        if agent == 'claude': args = ['claude', '-p', '--setting-sources', '', '--disable-slash-commands', '--strict-mcp-config', '--tools', '', '--no-session-persistence', '--output-format', 'json', '--model', 'claude-opus-5-6', '--json-schema', schema]
        else: args = ['codex', 'exec', '--ephemeral', '--json', '--ignore-user-config', '--skip-git-repo-check', '-m', 'gpt-6.3-astra', '-c', 'sandbox_mode="read-only"', '-c', 'web_search="disabled"', '-c', 'project_doc_max_bytes=0', '-c', 'model_reasoning_effort="high"', '--output-schema', 'schema.json', '-']
        env = agents.agent_environment(agent); env['PWD'] = str(work); done = subprocess.run(args, input=text, capture_output=True, text=True, cwd=work, env=env, timeout=1700); r = {'agent': agent, 'exit': done.returncode, 'stderr': done.stderr[-600:]}
        try:
            if agent == 'claude': body = json.loads(done.stdout); r.update(cost=body.get('total_cost_usd'), review=body.get('structured_output'))
            else: items = [json.loads(l)['item'] for l in done.stdout.splitlines() if '"item.completed"' in l]; r.update(tools=[i.get('command') for i in items if i.get('type') == 'command_execution'], review=json.loads([i['text'] for i in items if i.get('type') == 'agent_message'][-1]))
        except (ValueError, KeyError, IndexError) as e: r.update(error=str(e), raw=done.stdout[-3000:])
        return r
    with ThreadPoolExecutor(2) as pool: result = [r for r in first['reviews'] if r['agent'] == 'claude'] + list(pool.map(review, ['codex']))
    out.write_text(json.dumps({'names': names, 'reviews': result}, ensure_ascii=False, indent=1) + '\n'); print(json.dumps({'names': names, 'reviews': result}, ensure_ascii=False, indent=1))
