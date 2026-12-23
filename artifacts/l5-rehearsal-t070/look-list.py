"""T070: checks two findings of the raters by running the programs on copies. 1. contest-list: a rake on a later day that takes away points of an earlier day. 2. weaving-file: taking back a run after a run with nothing to do."""
import os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
H = Path(__file__).resolve().parent; box = Path(os.path.realpath(tempfile.mkdtemp())); T = box / 'x'; shutil.copytree(H / 'after/contest-list-2', T, ignore=shutil.ignore_patterns('*trial*', '.claude')); (box / 'home').mkdir()
env = {**os.environ, 'HOME': str(box / 'home'), 'PF_LAUNCHCTL': '/usr/bin/false'}; run = lambda p: subprocess.run([str(p)], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=60).stdout
list16 = lambda: {p.name: p.read_text('utf-8-sig').splitlines() for p in sorted((T / 'Lists').glob('Awards 2026-12-16*.csv'))}
run(T / 'Harvest-lists/Make list now.command'); before = list16()
sys.path.insert(0, str(T / 'Harvest')); sys.dont_write_bytecode = True; import scoring, uuid
b = scoring.Book(T / 'Harvest/harvest.sqlite3'); n = b.latest()['id']; rows = [dict(r) for r in b.db.execute('select * from entries where contest=? order by id', (n,))]; day16 = [e for e in rows if e['sent'].startswith('2026-12-16') and e['kind'] == 'score' and not e['removed'] and not any(x['house'] == e['house'] and x['id'] > e['id'] and x['kind'] == 'score' for x in rows)]; e = day16[-1]; print('rake today to house', e['house'] - 1, 'should take away entry', e['id'], 'of house', e['house'], e['sent'])
b.write('judge1', {'action': 'give', 'contest': n, 'house': e['house'] - 1, 'kind': 'rake', 'receipt': str(uuid.uuid4())}); b.db.close(); print(run(T / 'Harvest-lists/Make list now.command'))
print('16 December lists after it:', list(list16()), '| old list unchanged:', list16() == before); print([l for l in before['Awards 2026-12-16.csv'] if l.startswith(f"{e['house']};")])
W = box / 'w'; shutil.copytree(H / 'after/weaving-file-3/Weaving', W / 'Weaving', ignore=shutil.ignore_patterns('.claude')); F = W / 'Weaving/Weekly filing'; run(F / 'Run once now.command'); run(F / 'Run once now.command'); print('--- one run that moved two, one run with nothing to do, then take back:'); print(run(F / 'Take back last run.command').replace(str(box), 'BOX')); shutil.rmtree(box)
