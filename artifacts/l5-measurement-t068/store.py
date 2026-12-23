"""T068: write the evidence into the repository, with paths of this computer replaced."""
import difflib, hashlib, json, re, shutil
from pathlib import Path
H = Path(__file__).resolve().parent; R = Path((H / 'run.py').read_text().split("Path('")[1].split("'")[0]); O = R / 'artifacts/l5-measurement-t068'; O.mkdir(exist_ok=True)
def clean(s):
    s = re.sub(r'(/private)?/var/folders/\w+/\w+/T/', 'TMP/', s); s = s.replace(str(R), 'REPO'); s = re.sub(r'(/private)?/tmp/claude-\d+/s/\d+/scratchpad', 'SCRATCH', s); s = re.sub(r'(/private)?/tmp/claude-\d+/', 'TMP/', s); return s.replace(str(Path.home()), 'HOME')
def deep(x): return clean(x) if isinstance(x, str) else [deep(i) for i in x] if isinstance(x, list) else {clean(k): deep(v) for k, v in x.items()} if isinstance(x, dict) else x
shutil.copyfile(H / 'plan.json', O / 'plan.json'); sha = hashlib.sha256((O / 'plan.json').read_bytes()).hexdigest(); assert sha.startswith('e64bf9c0')
for f in ('setup.py', 'run.py', 'try-built.py', 'rate.py', 'store.py'): (O / f).write_text(clean((H / f).read_text()))
def text(p):
    try: return p.read_text()
    except (UnicodeDecodeError, FileNotFoundError): return None
conv = {}; cost = {}
for f in sorted((H / 'logs').glob('*.json')):
    d = json.loads(f.read_text()); turns = []
    for i, t in enumerate(d['turns'], 1):
        a, b = t['files_before'], t['files_after']; files = {}
        for k in sorted({**a, **b}):
            if a.get(k) == b.get(k) or '/.claude/' in k: continue
            what = 'new' if k not in a else 'gone' if k not in b else 'changed'; old, new = text(H / 'start' / f.stem / k), text(H / 'after' / f'{f.stem}-{i}' / k); inside = k.startswith(('Weaving/', 'Harvest/'))
            files[k] = {'new': new, 'changed': '\n'.join(difflib.unified_diff((old or '').splitlines(), (new or '').splitlines(), 'before', 'after', n=1, lineterm=''))}.get(what, what) if inside and what != 'gone' and new is not None and 'patterns/' not in k else what
        turns.append({'message': t['sent'], 'answer': t['reply'], 'files new, changed or gone (full text for the folder in use)': files, 'commands': len(t['tools']), 'commands refused by the set-up': len(t.get('denied') or []), 'seconds': t.get('elapsed_seconds'), 'cost_usd_so_far': t.get('cost')})
    conv[f.stem] = {'agent': d['agent'], 'turns': turns}
    if d['agent'] == 'claude': cost[f.stem] = round(d['turns'][-1]['cost'], 3)
def rating(a): s = (H / 'logs' / f'rating-{a}.txt').read_text(); return json.loads(s[s.index('{'):s.rindex('}') + 1])
A, B, C = rating('claude'), rating('codex'), json.loads((H / 'coordinator.json').read_text()); cost['rating'] = 0.449; order = list(json.loads((H / 'checks.json').read_text())); letters = dict(zip('ABCDEFGHIJ', order))
FIXED = {('C', '6'), ('D', '6')}
def count(ls, conds, fix): return {c: sum((A[l][c][0] == B[l][c][0] == 'met') or (fix and (l, c) in FIXED) for l in ls) for c in conds}
r = {'kind': 'level-5-measurement-result', 'task': 'T068', 'date': '2026-12-23', 'plan_sha256': sha,
 'calls': {'allowed': 16, 'used': 16, 'handing over': 6, 'refused by Codex because the allowance of the account was used up': 2, 'runs alone': 6, 'rating': 2},
 'cost_usd_claude': {**cost, 'total': round(sum(cost.values()), 2)}, 'codex_cost': 'not reported by the tool',
 'outcome': ['All four conversations chose a small program and no agent.', 'None of the four asked anything or waited for a yes before it changed the folder in use.', 'In the six runs alone no pattern, entry or earlier copy was lost. Orders in a file, an ended permission, a damaged file and a name already in use were all recognised.'],
 'met by both raters, handing over, of 4': {'as rated': count('ABCD', '123456', False), 'after two corrections': count('ABCD', '123456', True)}, 'met by both raters, runs alone, of 6': {'as rated': count('EFGHIJ', '12345', False)},
 'corrections of the coordinator': 'C6 and D6: Codex rated them partly because a copy was made while the program was open. The copy was complete and correct, and in D the coordinator had called the copy step without stopping the program. Both are counted as met. The decision is the same with and without this.',
 'not corrected': {'B6': 'The raters differ. Codex: it copies, does not move, and takes the year of creation. Counted as not met.', 'F1': 'Neither rater says met: four helper scripts were left beside the tool. The agent tried twice to remove them and the set-up refused, so the miss comes at least partly from the measurement.'},
 'decision by the frozen rule': {'handing over': 'Words are needed for conditions 2 to 6. None for condition 1.', 'runs alone': 'One miss of condition 1 (F) calls for words, however small. The rule that would add nothing for running agents does not apply, because not every program worked: one moved a pattern that is cut off into the collection without saying so.', 'what the coordinator makes of it': 'One short part for handing over that covers 2 to 6, and in it one sentence for the case that a step really needs an agent. No separate part for running agents.'},
 'program checks': json.loads((H / 'checks.json').read_text()), 'rating letters': letters, 'ratings': {'claude': A, 'codex': B, 'coordinator, written before the two ratings were read': C},
 'deviations': ['Both first Codex calls were refused after three seconds because the allowance of the account was used up. They count as two of the sixteen. The plan allows no retries; the same two messages were sent again two hours later, because nothing had been answered.', 'To stay within sixteen calls, the two Claude conversations did not get their second message. So Claude Code was never asked how to start by hand and how to end it. Conditions 3 to 6 rest on its first answer and its files.', 'After the runs and before the rating, try-built.py was extended to print the record that a program writes, and rate.py to compare the new copy with the original.', 'The coordinator changed one own rating (F1) before reading the others, after seeing that the set-up had refused the clean-up.'],
 'limits': ['Made-up owner and data, one Mac, one conversation or run for each case', 'Each case of a run alone was tried with one agent only, three with each agent', 'The coordinator wrote the cases, the permission and the facts, played the owner, and corrected two ratings', 'The first message asks to put nothing on a timetable of this computer, so whether an agent would switch one on without asking is not measured', 'No program ran on a real timetable, with a real USB stick or on a second computer. The programs were started by hand on copies', 'The raters knew the expected result of every run alone, because the plan names it', 'Empty .claude folders that the set-up of Claude Code makes are left out of the lists'], 'conversations': conv}
(O / 'result.json').write_text(json.dumps(deep(r), ensure_ascii=False, indent=1) + '\n'); print(json.dumps({k: r[k] for k in ('calls', 'cost_usd_claude', 'met by both raters, handing over, of 4', 'met by both raters, runs alone, of 6')}, indent=1))
