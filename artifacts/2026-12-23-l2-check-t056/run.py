"""T056: every version checked once by each agent. No retries. Four calls at a time."""
import hashlib, json, re, shutil, subprocess, sys, tempfile, time, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
REPO, M = Path('<repository>'), Path(__file__).resolve().parent
sys.path.insert(0, str(REPO / 'src'))
from meta_vibe_coding import agents
WORDS = (M / 'words.txt').read_text().strip()
def sandbox(): return json.dumps({'sandbox': {'enabled': True, 'failIfUnavailable': True, 'autoAllowBashIfSandboxed': True, 'allowUnsandboxedCommands': False,
    'network': {'allowedDomains': [], 'allowLocalBinding': True}, 'filesystem': {'denyRead': [str(REPO), *[str(M.parent / t) for t in ('t053', 't054', 't055', 't056')]]}}})
def files(folder): return {str(p.relative_to(folder)): hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(folder.rglob('*')) if p.is_file()}
def one(job):
    version, agent, source = job
    folder = Path(tempfile.mkdtemp(prefix='check-', dir=M.parent)) / 'work'
    for name, body in source.items(): (folder / name).parent.mkdir(parents=True, exist_ok=True); (folder / name).write_bytes(body[0]); (folder / name).chmod(body[1])
    (folder / 'checking').mkdir(exist_ok=True); before = files(folder)
    if agent == 'claude': args = ['claude', '-p', '--setting-sources', '', '--disable-slash-commands', '--strict-mcp-config', '--settings', sandbox(), '--tools', 'Read,Write,Edit,Glob,Grep,Bash',
        '--permission-mode', 'acceptEdits', '--output-format', 'stream-json', '--verbose', '--model', 'claude-sonnet-5-6', '--session-id', str(uuid.uuid4())]
    else: args = ['codex', 'exec', '--json', '--ephemeral', '--ignore-user-config', '--skip-git-repo-check', '-m', 'gpt-6.3-astra', '-c', 'sandbox_mode="workspace-write"',
        '-c', 'sandbox_workspace_write.exclude_slash_tmp=true', '-c', 'sandbox_workspace_write.exclude_tmpdir_env_var=true', '-c', 'sandbox_workspace_write.network_access=false',
        '-c', 'web_search="disabled"', '-c', 'project_doc_max_bytes=0', '-c', 'model_reasoning_effort="high"', '-']
    env = agents.agent_environment(agent); env['PWD'] = str(folder); started = time.perf_counter()
    r = {'version': version, 'agent': agent, 'folder': str(folder)}
    try:
        done = subprocess.run(args, input=WORDS, capture_output=True, text=True, cwd=folder, env=env, timeout=1500); r['exit'] = done.returncode
        events = [json.loads(l) for l in done.stdout.splitlines() if l.strip().startswith('{')]
        if agent == 'claude':
            end = next((e for e in reversed(events) if e.get('type') == 'result'), {})
            r.update(reply=end.get('result'), cost=end.get('total_cost_usd'), denied=[d['tool_input'] for d in end.get('permission_denials') or []],
                tools=[b['input'].get('command') or b['name'] + ' ' + str(b['input'].get('file_path') or b['input'].get('pattern')) for e in events if e.get('type') == 'assistant' for b in e['message']['content'] if b.get('type') == 'tool_use'])
        else:
            items = [e['item'] for e in events if e.get('type') == 'item.completed']; said = [i['text'] for i in items if i.get('type') == 'agent_message']
            r.update(reply=said[-1] if said else None, tools=[i.get('command') or str([c.get('path') for c in i.get('changes', [])]) for i in items if i.get('type') in ('command_execution', 'file_change')])
        if done.returncode: r['stderr'] = done.stderr[-500:]
    except subprocess.TimeoutExpired: r['exit'] = 'timeout'
    r['elapsed_seconds'] = round(time.perf_counter() - started, 1); after = files(folder)
    r['tool_changed'] = [k for k in {**before, **after} if k.startswith(('tool/', 'agreed.md')) and before.get(k) != after.get(k)]
    try: r['parsed'] = json.loads(re.findall(r'\{\s*"points"[\s\S]*\}', r.get('reply') or '')[-1])
    except (IndexError, ValueError): r['parsed'] = None
    print(version, agent, r['exit'], r['elapsed_seconds'], r.get('cost'), 'json' if r['parsed'] else 'NO JSON', flush=True); return r
if __name__ == '__main__':
    V = ['R-sound', 'T-open', 'R-weight', 'T-sound', 'R-name', 'T-hands']
    source = {v: {str(p.relative_to(M / 'versions' / v)): (p.read_bytes(), p.stat().st_mode & 0o777) for p in (M / 'versions' / v).rglob('*') if p.is_file()} for v in V}
    hidden = [M / 'versions', M / 'check', M / 'make.py', M.parent / 't054', M.parent / 't055', *[REPO / 'artifacts' / f'2026-12-23-l1-build-t05{n}' for n in (4, 5)]]
    modes = {p: p.stat().st_mode & 0o777 for p in hidden}
    for p in hidden: p.chmod(0)
    try:
        with ThreadPoolExecutor(4) as pool: results = list(pool.map(one, [(v, a, source[v]) for v in V for a in ('claude', 'codex')]))
    finally:
        for p, m in modes.items(): p.chmod(m)
    (M / 'results.json').write_text(json.dumps(results, ensure_ascii=False, indent=1) + '\n')
