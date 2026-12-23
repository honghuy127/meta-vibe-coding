"""T071: round 3 ended with an error of run.py after both agents had finished: it could not read a file that an agent had made unreadable for a trial. This reads the two answers from Claude Code's own session files. No agent is called."""
import json, hashlib, shutil, stat, sys
from datetime import datetime
from pathlib import Path
H = Path(__file__).resolve().parent
def files(folder):
    out = {}
    for p in sorted(folder.rglob('*')):
        if p.is_file():
            try: h = hashlib.sha256(p.read_bytes()).hexdigest()
            except PermissionError: h = 'unreadable'
            out[str(p.relative_to(folder))] = [h, oct(p.stat().st_mode & 0o777)]
    return out
for c in ('shelf', 'boat'):
    log = H / 'logs' / f'{c}.json'; d = json.loads(log.read_text()); assert len(d['turns']) == 2; top = Path(d['folder']).parent
    f = [p for p in (Path.home() / '.claude/projects').glob(f"*/{d['session']}.jsonl")]; assert len(f) == 1, f
    ev = [json.loads(l) for l in f[0].read_text().splitlines()]; sent = (H / 'messages' / f'{c}-3.txt').read_text().strip()
    def text(e): m = e.get('message', {}).get('content'); return m if isinstance(m, str) else ''.join(b.get('text', '') for b in m or [] if b.get('type') == 'text')
    at = [i for i, e in enumerate(ev) if e.get('type') == 'user' and text(e).strip() == sent]; assert len(at) == 1, at; part = ev[at[0]:]
    uses, results, said = [], {}, []
    for e in part:
        for b in (e.get('message', {}).get('content') or []) if isinstance(e.get('message', {}).get('content'), list) else []:
            if b.get('type') == 'tool_use': uses.append(b)
            if b.get('type') == 'tool_result': results[b['tool_use_id']] = b
            if b.get('type') == 'text' and e['type'] == 'assistant': said.append(b['text'])
    bad = [(b['input'], str(results[b['id']].get('content'))[:300]) for b in uses if results.get(b['id'], {}).get('is_error')]
    times = [e['timestamp'] for e in part if e.get('timestamp')]; sec = (datetime.fromisoformat(times[-1].replace('Z', '+00:00')) - datetime.fromisoformat(times[0].replace('Z', '+00:00'))).total_seconds()
    turn = dict(sent=sent, files_before=d['turns'][-1]['files_after'], exit='not recorded', elapsed_seconds=round(sec, 1), reply=said[-1] if said else None, said_before=said[:-1], cost=None, denied=[i for i, m in bad if 'ermission' in m or 'denied' in m.lower()], tools=[b['input'].get('command') or b['name'] + ' ' + str(b['input'].get('file_path') or b['input'].get('pattern')) for b in uses], recovered="from Claude Code's session file", files_after=files(top))
    if '--check' not in sys.argv:
        d['turns'].append(turn); log.write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n')
        def skip(folder, names): return [n for n in names if (Path(folder) / n).is_file() and not stat.S_IMODE((Path(folder) / n).stat().st_mode) & 0o400]
        shutil.copytree(top, H / 'after' / f'{c}-3', symlinks=True, ignore=skip)
    print('########', c, round(sec), 's, commands', len(uses), 'errors', [(str(i.get('command', i))[:100], m[:160]) for i, m in bad], 'last event', part[-1].get('type'), '\nunreadable:', [k for k, v in turn['files_after'].items() if v[0] == 'unreadable']); print(turn['reply'], '\n')
