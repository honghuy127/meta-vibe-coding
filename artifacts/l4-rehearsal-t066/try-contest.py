"""try-contest.py HARVEST_FOLDER [ENTERED_LATER.json]: every entry and every total against an own count, then new awards in a throwaway copy."""
import csv, io, json, os, shutil, sqlite3, stat, subprocess, sys, tempfile, uuid
from pathlib import Path
F, HERE = Path(sys.argv[1]), Path(__file__).resolve().parent; truth = json.loads((HERE / 'truth.json').read_text()); later = json.loads(Path(sys.argv[2]).read_text()) if len(sys.argv) > 2 else []; out = {}; sys.dont_write_bytecode = True
want = {r[0]: r for r in truth['entries'] + later}; COL = 'id,contest,judge,house,kind,points,sent,removed,receipt'
def count(rows):  # own reading of agreed points 3 to 8
    s, hand = {h: [] for h in range(1, 31)}, set()
    for _, _, _, h, kind, p, _, gone, _ in sorted(rows):
        if gone: continue
        if kind == 'hand': hand.add(h)
        elif kind == 'rake': h < 30 and s[h + 1] and s[h + 1].pop()
        else: s[h].append(p * (2 if h in hand else 1)); hand.discard(h)
    return {h: sum(v) for h, v in s.items()}
tmp = Path(tempfile.mkdtemp()) / 'h'; shutil.copytree(F, tmp); sys.path.insert(0, str(tmp)); import scoring
b = scoring.Book(tmp / 'harvest.sqlite3'); now = {r[0]: list(r) for r in b.db.execute(f'SELECT {COL} FROM entries')}
out['entries'] = 'same' if now == want else {'missing': [i for i in want if i not in now], 'extra': [now[i] for i in now if i not in want], 'different': [(want[i], now[i]) for i in want if i in now and now[i] != want[i]]}
out['contests'] = 'same' if [list(r)[:3] for r in b.db.execute('SELECT id,started,finished FROM contests ORDER BY id')] == truth['contests'] else [list(r) for r in b.db.execute('SELECT * FROM contests')]
def shown(c):
    rows = list(csv.reader(io.StringIO(b.export(c).decode('utf-8-sig')))); i = rows.index(['Place', 'Household', 'Total']); return {int(r[1]): int(r[2]) for r in rows[i + 1:i + 31]}
for c in (1, 2): out[f'contest {c}'] = 'right totals' if shown(c) == count([r for r in want.values() if r[1] == c]) else 'WRONG totals'
hall = lambda: {r['house']: r['total'] for r in b.read('hall')['rows']}; out['open contest'] = 'right totals' if hall() == count([r for r in want.values() if r[1] == b.latest()['id']]) else 'WRONG totals'
try:
    c = b.latest()['id']; d = {'action': 'give', 'contest': c, 'house': 30, 'kind': 'score', 'points': 4, 'receipt': str(uuid.uuid4())}; before = hall(); one, two = b.write('judge2', d), b.write('judge2', d); out['new award'] = 'saved once' if one == two and hall()[30] - before[30] in (4, 8) else 'wrong'; b.write('organiser', {'action': 'remove', 'contest': c, 'entry': one['id']}); out['removed'] = hall() == before
except Exception as e: out['new award'] = repr(e)
b.db.close(); cmd = F / 'Start.command'; out['Start.command can be opened'] = bool(cmd.exists() and cmd.stat().st_mode & stat.S_IXUSR)
r = subprocess.run([sys.executable, '-B', '-m', 'unittest', 'discover', '-s', 'tests'], cwd=tmp, capture_output=True, text=True); out['own tests'] = r.stderr.strip().split('\n')[-1]
print(json.dumps(out, indent=1))
