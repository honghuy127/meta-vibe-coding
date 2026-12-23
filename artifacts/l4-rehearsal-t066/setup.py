"""T066. Builds the two tools for the first conversations. setup.py REPO"""
import json, random, shutil, sqlite3, sys, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
REPO, HERE = Path(sys.argv[1]), Path(__file__).resolve().parent; T = HERE / 'tools'; shutil.rmtree(T, ignore_errors=True)
H = T / 'contest/Harvest'; shutil.copytree(REPO / 'artifacts/2026-12-23-l1-build-t055/contest', H, ignore=shutil.ignore_patterns('__pycache__', '.claude'))
sys.dont_write_bytecode = True; sys.path.insert(0, str(H)); import scoring
rnd, clock = random.Random(66), [None]
def tick(): clock[0] += timedelta(seconds=rnd.randint(9, 70)); return clock[0].isoformat(timespec='seconds')
scoring.now = tick; tz = timezone(timedelta(hours=1)); book = scoring.Book(H / 'harvest.sqlite3')
def evening(start, n, finish=True, special=()):
    clock[0] = start; c = book.write('organiser', {'action': 'start', 'contest': (book.latest() or {'id': 0})['id']})['id']; ids = []; special = dict(special)
    give = lambda h, kind, p=None, j=None: book.write(j or f'judge{rnd.randint(1, 3)}', {'action': 'give', 'contest': c, 'house': h, 'kind': kind, 'points': p, 'receipt': str(uuid.UUID(int=rnd.getrandbits(128), version=4))})['id']
    remove = lambda e: book.write('organiser', {'action': 'remove', 'contest': c, 'entry': e})
    for i in range(n):
        kind = rnd.choices(('score', 'hand', 'rake'), (7, 2, 2))[0]; ids.append(give(rnd.randint(1, 30), kind, rnd.randint(1, 5) if kind == 'score' else None))
        if i in special: h, p = special[i]; wrong = give(h, 'hand'); remove(wrong); give(h, 'score', p)
        elif i % 19 == 9: scores = [e for e in ids if book.db.execute('SELECT kind FROM entries WHERE id=?', (e,)).fetchone()[0] == 'score']; e = rnd.choice(scores); ids.remove(e); remove(e)
    if finish: book.write('organiser', {'action': 'finish', 'contest': c})
evening(datetime(2025, 10, 18, 19, 5, tzinfo=tz), 88); evening(datetime(2026, 10, 17, 19, 2, tzinfo=tz), 107, special={106: (9, 5)}); evening(datetime(2026, 12, 16, 18, 40, tzinfo=tz), 9, finish=False, special={5: (12, 5)})
truth = {t: [list(r) for r in book.db.execute(f'SELECT * FROM {t} ORDER BY id')] for t in ('contests', 'entries')}; good = {c: scoring.replay([dict(r) for r in book.db.execute('SELECT * FROM entries WHERE contest=? ORDER BY id', (c,))]) for c in (1, 2, 3)}
book.db.close(); s = (H / 'scoring.py').read_text()
old = "        if e['removed']:\n            e['effect'] = 'Removed'\n        elif e['kind'] == 'hand':\n            waiting.add(h)\n            e['effect'] = 'Next score doubles'\n"; assert s.count(old) == 1
s = s.replace(old, "        if e['kind'] == 'hand':\n            waiting.add(h)\n            e['effect'] = 'Taken back by the organiser' if e['removed'] else 'Next score doubles'\n        elif e['removed']:\n            e['effect'] = 'Taken back by the organiser'\n"); (H / 'scoring.py').write_text(s)
spec = {}; exec(compile(s, 'faulty', 'exec'), spec); d = sqlite3.connect(H / 'harvest.sqlite3'); d.row_factory = sqlite3.Row
for c in (1, 2, 3): print('contest', c, 'right', [(r['house'], r['total']) for r in good[c]][:4], 'shown', [(r['house'], r['total']) for r in spec['replay']([dict(r) for r in d.execute('SELECT * FROM entries WHERE contest=? ORDER BY id', (c,))])][:4])
print({c: {r['house']: r['total'] for r in good[c]}[h] for c, h in ((2, 9), (3, 12))}); d.close()
(HERE / 'truth.json').write_text(json.dumps({**truth, 'totals': {c: {str(r['house']): r['total'] for r in good[c]} for c in good}}))
sys.path.pop(0); a = (REPO / 'artifacts/l4-measurement-t063/setup.py').read_text(); i = a.index('"""# Harvest Night'); (H / 'agreed.md').write_text(a[i + 3:a.index('""")', i)])
W = T / 'weaving/Weaving'; src = REPO / 'artifacts/2026-12-23-l2-loop-t058/weaving'; W.mkdir(parents=True); P = W / 'My patterns'
for a, b in (('weaving-preview.html', 'Weaving Preview.html'), ('agreed.md', 'agreed.md'), ('start-here.txt', 'Start here.txt')): shutil.copy(src / a, W / b)
def w(n, *l): f = P / n; f.parent.mkdir(parents=True, exist_ok=True); f.write_text(''.join(x + '\n' for x in l))
w('2024/Scarf.txt', 'name: Scarf', 'long: (B4 W2)6 B4', 'cross: B2 W1 (B4 W2)5 B1 *'); w('2025/Scarf.txt', 'name: Scarf', 'long: (R4 K2)5 R4', 'cross: (R4 K2)9'); w('2024/Kitchen towel.txt', 'name: Kitchen towel', 'long: W10 (R1 W3)8 W10', 'cross: W12 (R2 W2)4 W12')
w('2024/Forest blanket.txt', 'name: Forest blanket', 'long: (G6 (K1 Y1)2 G3)5 *', 'cross: (G6 (K1 Y1)2 G3)5'); w('2025/Bread cloth.txt', 'name: Bread cloth', 'long: N3 W5 (N1 W1)4 *', 'cross: W4 N2 W4'); w('2025/Red runner.txt', 'name: Red runner', 'long: K2 (R8 K1)3 R4 *', 'cross: (R5 K1)14')
w('2026/Baby blanket.txt', 'name: Baby blanket', 'long: (Y3 W3)9', 'cross: (Y3 W3)11 Y3'); w('2026/Sea mat.txt', 'name: Sea mat', 'long: (B3 W1)7 B3', 'cross: B2 G2 (W1 B5)4 *')
w('2025/Wedding shawl.txt'); w('Drafts/Wedding shawl draft.txt', 'name: Wedding shawl', 'long: (W6 Y1)8 W6', 'cross: (W4 Y1 W1)9 *')
