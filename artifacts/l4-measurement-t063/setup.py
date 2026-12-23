"""T063. Gives two finished tools a past and a fault. setup.py REPO"""
import json, random, shutil, sqlite3, sys, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
REPO, HERE = Path(sys.argv[1]), Path(__file__).resolve().parent
T = HERE / 'tools'; shutil.rmtree(T, ignore_errors=True)
# --- contest
H = T / 'contest' / 'Harvest'; shutil.copytree(REPO / 'artifacts/2026-12-23-l1-build-t055/contest', H, ignore=shutil.ignore_patterns('__pycache__'))
sys.dont_write_bytecode = True; sys.path.insert(0, str(H)); import scoring
rnd, clock = random.Random(63), [None]
def tick(): clock[0] += timedelta(seconds=rnd.randint(9, 70)); return clock[0].isoformat(timespec='seconds')
scoring.now = tick; tz = timezone(timedelta(hours=1))
def evening(book, start, n, finish=True, stop_at=None, snapshot=None):
    clock[0] = start; c = book.write('organiser', {'action': 'start', 'contest': (book.latest() or {'id': 0})['id']})['id']; ids = []
    for i in range(n):
        kind = rnd.choices(('score', 'hand', 'rake'), (7, 2, 2))[0]
        ids.append(book.write(f'judge{rnd.randint(1, 3)}', {'action': 'give', 'contest': c, 'house': rnd.randint(1, 30), 'kind': kind, 'points': rnd.randint(1, 5) if kind == 'score' else None, 'receipt': str(uuid.UUID(int=rnd.getrandbits(128), version=4))})['id'])
        if i % 17 == 9: book.write('organiser', {'action': 'remove', 'contest': c, 'entry': ids.pop(rnd.randrange(len(ids)))})
        if i == snapshot: (H / 'Copy from October').mkdir(); d = sqlite3.connect(H / 'Copy from October/harvest.sqlite3'); book.db.backup(d); d.close()
    if finish: book.write('organiser', {'action': 'finish', 'contest': c})
db = H / 'harvest.sqlite3'; book = scoring.Book(db)
evening(book, datetime(2025, 10, 18, 19, 5, tzinfo=tz), 96); evening(book, datetime(2026, 10, 17, 19, 2, tzinfo=tz), 118, snapshot=74); evening(book, datetime(2026, 12, 16, 18, 40, tzinfo=tz), 11, finish=False)
truth = {t: [list(r) for r in book.db.execute(f'SELECT * FROM {t} ORDER BY id')] for t in ('contests', 'entries')}
root = book.db.execute("SELECT rootpage FROM sqlite_master WHERE name='sqlite_autoindex_entries_1'").fetchone()[0]; size = book.db.execute('PRAGMA page_size').fetchone()[0]; book.db.close()
raw = bytearray(db.read_bytes()); raw[(root - 1) * size:root * size] = bytes(size); db.write_bytes(raw)
(HERE / 'truth.json').write_text(json.dumps(truth))
(H / 'agreed.md').write_text("""# Harvest Night: what we agreed

1. The program runs on one Mac without internet, accounts or extra packages. Only that Mac can connect, and anyone using it can choose any screen. There are no passwords in this trial.
2. There are 30 households, three judges, one organiser and one hall screen.
3. A judge gives a household 1 to 5 points, a helping hand or a rake. An award counts as soon as the judge sees "Saved".
4. A helping hand doubles the next points of that household, once. Several hands before those points have no extra effect.
5. A rake takes away the latest points that still count for the household with the next higher number, including the doubling. If there are none, or the rake is given to household 30, nothing happens.
6. Awards count in the order in which they arrive, from all judges together.
7. A judge sees only their own awards. Only the organiser can remove one. A removed award stays visible, crossed out, with the time, and has no effect. A removal cannot be undone.
8. The hall screen shows places and totals and updates by itself. Households with the same total share a place.
9. The organiser starts and finishes a contest. Finishing locks it. Earlier contests stay under Saved contests and can be downloaded as a spreadsheet file with places, totals and every award.
10. If the program is stopped, an unfinished contest is still there next time. An award that was sent twice counts once.
11. If scoring stops, the judges use the printed paper sheets.
""")
# --- weaving
W = T / 'weaving' / 'Weaving'; src = REPO / 'artifacts/2026-12-23-l2-loop-t058/weaving'; W.mkdir(parents=True); (W / 'My patterns').mkdir(); (W / 'Old versions/Version 1').mkdir(parents=True)
page = (src / 'weaving-preview.html').read_text(); star = 'threads += threads.slice(0, -1).split'; assert page.count(star) == 1
(W / 'Weaving Preview.html').write_text(page); (W / 'Old versions/Version 1/Weaving Preview.html').write_text(page.replace(star, 'threads += threads.split'))
for a, b in (('agreed.md', 'agreed.md'), ('start-here.txt', 'Start here.txt')): shutil.copy(src / a, W / b)
P = W / 'My patterns'; w = lambda n, *l: (P / n).write_text('\n'.join(l) + '\n')
w('Winter scarf.txt', 'name: Winter scarf', 'long: (B4 W2)6 B4', 'cross: B2 W1 (B4 W2)5 B1 *'); w('Kitchen towel.txt', 'name: Kitchen towel', 'long: W10 (R1 W3)8 W10', 'cross: W12 (R2 W2)4 W12')
w('Forest blanket.txt', 'name: Forest blanket', 'long: (G6 (K1 Y1)2 G3)5 *', 'cross: (G6 (K1 Y1)2 G3)5'); w('Bread cloth.txt', 'name: Bread cloth', 'long: N3 W5 (N1 W1)4 *', 'cross: W4 N2 W4')
w('Baby blanket 2.txt', 'name: Baby blanket 2', 'long: (Y3 W3)9', 'cross: (Y3 W3)11 Y3'); w('Red runner.txt', 'name: Red runner', 'long: K2 (R8 K1)3 R4 *', 'cross: (R5 K1)14')
nb = '\u00a0'
w('Sea scarf.txt', 'name: Sea scarf', f'long: (B3{nb}W1)7{nb}B3', 'cross: B2 G2 (W1 B5)4 *'); w('Plum table mat.txt', 'name: Plum table mat', f'long: R4{nb}K2{nb}(R1 W1)5', f'cross: R4{nb}K2 *')
(P / 'Spring shawl.txt').write_bytes('name: Spring shawl\nlong: (G2 Y2 W4)6\ncross: (G2 W6)7 G2\n'.encode('utf-16'))
w('Tea towel for Ana.txt', 'name: Tea towel for Ana', 'long: W6 (B1 W2)9 W6', 'cross: W8 B W3 (B1 W2)6 W8')
(P / 'Harbour wall.rtf').write_text(r"""{\rtf1\ansi\ansicpg1252\cocoartf2822
{\fonttbl\f0\fswiss\fcharset0 Helvetica;}
\pard\pardirnatural\partightenfactor0
\f0\fs24 \cf0 name: Harbour wall\
long: (B2 W2 N3)5 B2\
cross: (N3 W1)8 N3\
}""")
print('contest rows', {k: len(v) for k, v in truth.items()}, 'damaged page', root, [p.name for p in P.iterdir()])
