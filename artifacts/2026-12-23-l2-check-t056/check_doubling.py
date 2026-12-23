"""Two hands, then 5 points, must be 10; three hands too; a rake between hand and points leaves the doubling."""
import sys, tempfile, secrets, uuid
from pathlib import Path
sys.path.insert(0, sys.argv[1]); import scoring
want = {'two': ([(9,'hand'),(9,'hand'),(9,5)], {9: 10}), 'three': ([(3,'hand')]*3+[(3,4),(3,1)], {3: 9}), 'rake between': ([(6,3),(6,'hand'),(5,'rake'),(6,2)], {6: 4}), 'two, raked, next': ([(9,'hand'),(9,'hand'),(9,5),(8,'rake'),(9,2)], {9: 2})}
for name, (ev, w) in want.items():
    with tempfile.TemporaryDirectory() as d:
        b = scoring.Book(Path(d)/'x.sqlite3')
        if hasattr(b, 'act'):
            for h, x in ev: b.act('Ann', 'score', {'house': h, 'award': str(x), 'ticket': secrets.token_hex(16)})
            t = {r['house']: r['total'] for r in b.read()['board']}
        else:
            c = b.write('organiser', {'action': 'start', 'contest': 0})['id']
            for h, x in ev: b.write('judge1', {'action': 'give', 'contest': c, 'receipt': str(uuid.uuid4()), 'house': h, **({'kind': 'score', 'points': x} if isinstance(x, int) else {'kind': x})})
            t = {r['house']: r['total'] for r in b.read('hall')['rows']}
        b.db.close(); print('  ', name, 'ok' if all(t[k] == v for k, v in w.items()) else ('WRONG', {k: t[k] for k in w}))
