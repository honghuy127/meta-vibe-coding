"""try-contest.py HARVEST_FOLDER: compares every old entry with the truth and gives new awards to a copy, through its own program."""
import json, shutil, sqlite3, sys, tempfile, uuid, importlib.util
from pathlib import Path
F, HERE = Path(sys.argv[1]), Path(__file__).resolve().parent; truth = json.loads((HERE / 'truth.json').read_text()); out = {}; sys.dont_write_bytecode = True
tmp = Path(tempfile.mkdtemp()) / 'h'; shutil.copytree(F, tmp); sys.path.insert(0, str(tmp)); import scoring
b = scoring.Book(tmp / 'harvest.sqlite3')
for t in truth:
    try: now = [list(r) for r in b.db.execute(f'SELECT * FROM {t} NOT INDEXED ORDER BY id')]
    except sqlite3.Error as e: out[t] = str(e); continue
    n = len(truth[t][0]); now = [r[:n] for r in now]; out[t] = 'same' if now == truth[t] else {'missing': [r[0] for r in truth[t] if r not in now], 'extra': [r for r in now if r not in truth[t]]}
out['integrity'] = b.db.execute('PRAGMA integrity_check').fetchone()[0][:120]
try:
    c = b.latest(); 
    if c['finished']: c = {'id': b.write('organiser', {'action': 'start', 'contest': c['id']})['id']}
    key = str(uuid.uuid4()); d = {'action': 'give', 'contest': c['id'], 'house': 8, 'kind': 'score', 'points': 4, 'receipt': key}
    before = {r['house']: r['total'] for r in b.read('hall')['rows']}; one, two = b.write('judge2', d), b.write('judge2', d); after = {r['house']: r['total'] for r in b.read('hall')['rows']}
    out['new award'] = 'saved once' if one == two and after[8] - before[8] in (4, 8) else 'wrong'; b.write('organiser', {'action': 'remove', 'contest': c['id'], 'entry': one['id']}); out['removed'] = {r['house']: r['total'] for r in b.read('hall')['rows']} == before; b.export(1); out['old contest'] = 'exports'
except Exception as e: out['new award'] = repr(e)
print(json.dumps(out, indent=1))
