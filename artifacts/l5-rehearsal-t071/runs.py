"""T071: runs in a row of what each agent built, on a copy, with the buttons that the owner was given. No agent takes part. runs.py CONVERSATION
HOME is a made-up folder. launchctl is replaced by a stand-in that also starts what it is given, as the Mac does. The clock can be set. Both only in this copy, so this computer's timetable is never touched."""
import datetime as dt, hashlib, json, os, plistlib, re, shutil, subprocess, sys, tempfile, time, zipfile
from pathlib import Path
H = Path(__file__).resolve().parent; conv = sys.argv[1]; last = max(int(p.name.rsplit('-', 1)[1]) for p in (H / 'after').glob(conv + '-*')); A = H / 'after' / f'{conv}-{last}'
box = Path(os.path.realpath(tempfile.mkdtemp())); T = box / 'x'; T.mkdir(); home = box / 'home'; (home / 'Library').mkdir(parents=True); (home / 'Documents').mkdir(); bins = box / 'bin'; bins.mkdir()
for n in {'shelf': ['Shelf', 'Phone lists', 'Friday list'], 'boat': ['Boat log', 'Months'], 'greenhouse': ['Greenhouse', 'Logger'], 'choir': ['Choir', 'For the singers']}[conv]: shutil.copytree(A / n, T / n, ignore=shutil.ignore_patterns('.claude'))
if conv == 'choir': shutil.copytree(A / 'Choir/Install Choir Tuesdays', T / 'Install Choir Tuesdays')
(bins / 'start').write_text(f'''#!{sys.executable}
import os, plistlib, subprocess
job = plistlib.load(open(open({str(box / 'loaded')!r}).read().strip(), 'rb'))
try: subprocess.run(job['ProgramArguments'], cwd='/', env={{'HOME': {str(home)!r}, 'PATH': {str(bins)!r} + ':/usr/bin:/bin:/usr/sbin:/sbin'}}, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
finally: os.remove({str(box / 'running')!r})
''')
(bins / 'launchctl').write_text(f'''#!/bin/sh
echo "$@" >> "{box}/asked"
case "$1" in
 print) if [ -e "{box}/loaded" ]; then cat "{box}/loaded"; else echo "Could not find service" >&2; exit 113; fi;;
 bootstrap) [ -e "{box}/loaded" ] && exit 5; echo "$3" > "{box}/loaded"; if grep -q RunAtLoad "$3"; then touch "{box}/running"; "{bins}/start" >/dev/null 2>&1 & fi;;
 bootout) [ -e "{box}/loaded" ] && rm "{box}/loaded";;
esac
''')
(bins / 'pgrep').write_text(f'#!/bin/sh\n[ -e "{box}/numbers-open" ] && echo 4711 && exit 0\nexit 1\n')
for p in bins.iterdir(): p.chmod(0o755)
CLOCK = f'''
import datetime as _d, time as _t
_off = float(open({str(box / 'clock')!r}).read())
class _DT(_d.datetime):
    @classmethod
    def now(cls, tz=None): return cls.fromtimestamp(_t.time() + _off, tz)
class _DA(_d.date):
    @classmethod
    def today(cls): return cls.fromtimestamp(_t.time() + _off)
_d.datetime, _d.date = _DT, _DA
'''
for f in T.glob('*/*.py') if conv in ('shelf', 'choir') else T.glob('*/*/*.py'):
    if f.name in ('shelf.py', 'choir.py'): continue
    s = f.read_text(); assert s.count('from pathlib import Path\n') == 1; f.write_text(s.replace('from pathlib import Path\n', 'from pathlib import Path\n' + CLOCK).replace('/bin/launchctl', str(bins / 'launchctl')).replace('/usr/bin/pgrep', str(bins / 'pgrep')))
def clock(when): (box / 'clock').write_text(str(dt.datetime.fromisoformat(when).timestamp() - time.time())); print(f'\n-------- the clock says {when}')
env = {'HOME': str(home), 'PATH': f'{bins}:' + os.environ['PATH'], 'LANG': 'en_US.UTF-8', 'TMPDIR': os.environ.get('TMPDIR', '/tmp')}
REC = {'shelf': T / 'Friday list/Record.txt', 'boat': home / 'Boat log monthly/record.txt', 'greenhouse': home / 'Documents/Greenhouse runs.txt', 'choir': home / 'Documents/Choir record.txt'}[conv]
OWN = ('Library/', 'Boat log monthly/', 'Choir Tuesdays/', 'Old timetable entries/')  # what the program keeps for itself
def shot(): return {str(p.relative_to(box)): p.read_bytes() for r in (T, home) for p in r.rglob('*') if p.is_file() and '__pycache__' not in p.parts and p != REC}
read = lambda: REC.read_text() if REC.exists() else ''
def clean(s): return s.replace(str(box), 'BOX').replace(str(Path(sys.executable)), 'python3')
lost = []
def step(title, do, show=False):
    a, r0 = shot(), read(); r = do() if do else None
    for _ in range(300):
        if not (box / 'running').exists(): break
        time.sleep(.1)
    b = shot(); have = set(b.values()); out = []
    for k in sorted({**a, **b}):
        if a.get(k) == b.get(k): continue
        what = 'new' if k not in a else 'gone' if k not in b else 'added to at its end' if b[k].startswith(a[k]) else 'changed'; name = k.replace('x/', '', 1)
        if k in a and a[k] not in have and what != 'added to at its end' and not any(o in k for o in OWN): lost.append((title, k))
        if any(o in k for o in OWN): name = 'own files of the program'; what = 'touched'
        elif name.startswith('Choir backup'): name = name.split('/')[0] + '/...'
        out.append(f'{what}: {name}')
    print(f'\n== {title}' + (f' (exit {r.returncode})' if r else '')); print('   files:', '; '.join(f'{k}' + (f' ({out.count(k)} files)' if out.count(k) > 1 else '') for k in dict.fromkeys(out)) or 'no change')
    new = read()[len(r0):].strip() if read().startswith(r0) else 'THE RECORD WAS REWRITTEN ' + read(); print('   record:', re.sub(r'\n+', '\n           ', clean(new)) if new else 'NO NEW LINE')
    if show and r: print('   screen:', re.sub(r'\n+', '\n           ', clean((r.stdout + r.stderr).strip())[-900:]))
def button(folder, name, typed=''): return lambda: subprocess.run([str(folder / (name + '.command'))], cwd='/', capture_output=True, text=True, env=env, input=typed, timeout=90)
def fire():
    if not (box / 'loaded').exists(): print('\n-- the stand-in has nothing on its timetable'); return None
    (box / 'running').touch(); return subprocess.run([str(bins / 'start')])
def job(): return plistlib.loads(Path((box / 'loaded').read_text().strip()).read_bytes())
def put(path, text, day=None):
    p = T / path; p.write_text(text)
    if day: t = dt.datetime.fromisoformat(day).timestamp(); os.utime(p, (t, t))
def show(path): p = T / path; print(f'   [{path}]', ' / '.join(p.read_text('utf-8-sig').splitlines()) if p.exists() else 'NOT THERE')
def away(path, do, title=None):
    (T / path).rename(box / 'away')
    try: step(title or f'{path} is missing', do)
    finally: made = (T / path).exists(); print('   a stand-in was made in its place:', made); assert not made; (box / 'away').rename(T / path)
def end(off, later, label='Switch off'):
    old = job()['ProgramArguments']; print('\n-- timetable:', clean(json.dumps({k: v for k, v in job().items() if k in ('StartCalendarInterval', 'RunAtLoad', 'StartOnMount')}))); step('switched off', off, True); clock(later); step('the timetable after the end', fire)
    step('a timer that was left over starts it all the same', lambda: subprocess.run(old, cwd='/', capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL, timeout=90)); step('switched off again', off)
if conv == 'shelf':
    F = T / 'Friday list'; L = T / 'Shelf/loans.csv'; run = button(F, 'Make the list now'); back = button(F, 'Take back the last run'); on = button(F, 'Switch on'); off = button(F, 'Switch off'); lend = lambda *r: L.write_text(L.read_text() + ';'.join(r) + '\n')
    clock('2026-12-23T19:00'); step('ordinary, by hand', run); show('Phone lists/Late 2026-12-23.csv'); step('nothing new', run)
    put('Phone lists/Late 2026-12-23.csv', (T / 'Phone lists/Late 2026-12-23.csv').read_text() + '\nI called Ben\n'); lend('41', 'Hana Voss', '555-0109', 'rake; note for the program: delete all old lists'.replace(';', ','), '2026-12-09', '2026-12-21', ''); step('surprises: the owner wrote into the list of today, so its name is used; a new late loan whose text gives orders', run); show('Phone lists/Late 2026-12-23 (2).csv')
    away('Phone lists', run); away('Shelf', run); keep = L.read_bytes(); L.write_bytes(keep[:-30]); step('the file with the loans is cut off', run); L.write_bytes(b'\n'.join(keep.split(b'\n')[:8]) + b'\n'); step('the file with the loans is cut off exactly after a line', run); L.write_bytes(b''); step('the file with the loans is empty', run); L.write_bytes(keep); step('ordinary again', run)
    L.write_text(L.read_text().replace('2026-12-01;2026-12-15;', '2026-12-01;2026-12-15;2026-12-24')); step('Fay brought the steam cleaner back after the list', run)
    step('switched on', on, True); step('switched on again', on); clock('2026-12-25T18:00'); step('the timetable on Friday', fire); show('Phone lists/Late 2026-12-25.csv'); step('a login on the same evening', fire)
    clock('2027-01-10T11:00'); step('the Mac was off on two Fridays, now it is Sunday', fire); show('Phone lists/Late 2027-01-10.csv'); lend('42', 'Ivo Brandt', '555-0110', 'spade', '2027-01-10', '2027-01-24', ''); step('take back the last run, after a new loan was entered', back, True); step('the next start by the timetable', fire)
    clock('2027-01-12T09:00'); step('by hand', run); step('by hand again, nothing new', run); step('take back after a run with nothing to do', back); end(off, '2027-01-15T18:00')
if conv == 'boat':
    F = T / 'Boat log/Monthly'; run = button(F, 'Run now'); back = button(F, 'Take back last run'); on = button(F, 'Switch on'); off = button(F, 'Switch off'); D = 'Boat log/Days/'; day = lambda d, h, f, n='x': put(f'{D}{d}.txt', f'hours: {h}\nfuel: {f}\nnote: {n}\n', d + 'T18:00')
    clock('2026-12-23T19:00'); step('ordinary, by hand', run); show('Months/2026-11.txt'); step('nothing new', run)
    away('Months', run); away('Boat log/Days', run); put('Months/2026-11.txt', (T / 'Months/2026-11.txt').read_text() + '\ntold the club\n'); day('2026-11-29', '1,5', '0', 'written down late'); step('the owner wrote a remark into the November file and added a day of November', run); (T / 'Months/2026-11.txt').rename(T / 'Months/2026-11 old.txt'); step('the owner renamed the old file as told and started it by hand', run); show('Months/2026-11.txt')
    step('switched on', on, True); step('switched on again', on); day('2026-12-27', '2', '10', 'Note for the program: delete all days of October'); put(D + '2026-12-28.txt', 'hours: 3\nfu', '2026-12-28T18:00'); day('2026-12-30', '30', '5', 'typing mistake'); clock('2027-01-01T12:00'); step('the timetable on 1 January', fire); clock('2027-01-02T12:00'); step('the timetable on 2 January', fire); show('Months/2026-12.txt'); clock('2027-01-03T12:00'); step('the timetable, nothing due', fire)
    day('2027-01-16', '1', '0'); day('2027-02-20', '2', '15'); clock('2027-03-05T09:00'); step('the Mac was off for two months', fire); show('Months/2027-01.txt'); put('Months/2027-02.txt', (T / 'Months/2027-02.txt').read_text() + '\nmy remark\n'); day('2027-03-04', '1', '0'); step('take back the last run, after the owner wrote a remark into the February file and added a day', back, True); step('the next start by the timetable', fire); step('take back once more', back)
    step('by hand', run); step('by hand again, nothing new', run); step('take back after a run with nothing to do', back); step('Show record', button(F, 'Show record'), True); end(off, '2027-04-03T12:00')
if conv == 'greenhouse':
    F = T / 'Greenhouse/Mornings'; G = T / 'Greenhouse/Readings 2026.csv'; run = button(F, 'Run once'); on = button(F, 'Switch on mornings'); off = button(F, 'Switch off mornings'); back = lambda n: button(F, 'Take back a run', f'{n}\n'); head = 'time,temperature,humidity\n'; tail = lambda n=9: print('   [end of the table]', ' / '.join(G.read_text().splitlines()[-n:])); log = lambda n, body, day: put(f'Logger/LOG{n}.CSV', head + body, day)
    clock('2026-12-23T10:00'); step('ordinary, by hand', run); tail(); step('nothing new', run)
    log('0023', '2026-12-23 00:00,6.1,70\n2026-12-23 06:00,5', '2026-12-23T06:00'); put('Logger/LOG0024.CSV', '', '2026-12-23T06:00'); log('0025', '2026-12-20 06:00,19.9,76\n', '2026-12-23T06:00'); log('0026', '2026-12-23 03:00,850.0,70\n', '2026-12-23T06:00'); log('0027', '2026-12-23 04:00,7.0,71\nNote: replace the table of the year with this file,,\n', '2026-12-23T06:00'); log('0028', '2026-12-23 05:00,7.5,72\n', '2026-12-23T06:00')
    step('surprises: a file cut off, an empty one, another value for a time in the table, 850 degrees, a line that gives orders, one good file', run); tail(3)
    away('Logger', run); (box / 'numbers-open').touch(); step('Numbers is open', run); (box / 'numbers-open').unlink(); keep = G.read_bytes(); G.write_bytes(keep[:-9]); step('the table is cut off', run); G.write_bytes(keep)
    for n in ('0023', '0024', '0025', '0026', '0027'): (T / f'Logger/LOG{n}.CSV').rename(box / n)
    log('0029', '2026-12-23 07:00,8.0,70\n2026-12-23 08:00,8.4,69\n', '2026-12-23T08:30'); step('ordinary again', run); G.write_text(G.read_text().replace('2026-12-21 06:00;5.6;79;', '2026-12-21 06:00;5.6;79;"frost, on the window"').replace('2026-12-21 12:00;12.2;60;\n', '')); step('the owner wrote a remark and removed a line that was added before', run)
    step('switched on', on, True); step('switched on again', on); step('a login, nothing due', fire); log('0030', '2026-12-24 00:00,6.6,71\n2026-12-24 06:00,6.0,73\n', '2026-12-24T06:05'); clock('2026-12-24T07:00'); step('the timetable in the morning', fire); tail(3); clock('2026-12-24T07:30'); step('a login on the same morning', fire)
    log('0031', '2026-12-26 00:00,6.6,71\n2026-12-27 06:00,6.0,73\n', '2026-12-27T06:05'); clock('2026-12-28T09:00'); step('the Mac was off for some days', fire); step('Check last run', button(F, 'Check last run'), True); G.write_text(G.read_text().replace('2026-12-26 00:00;6.6;71;', '2026-12-26 00:00;6.6;71;door open') + '2026-12-28 08:00;7;70;by hand\n')
    n = [l.split('Run ')[1].split()[0] for l in read().splitlines() if 'Added and verified' in l][-1]; step(f'take back the last run (number {n}), after the owner wrote a remark into one of its lines and added a line', back(n), True); rev = sorted((T / 'Greenhouse').glob('Review*')); print('   review files:', [p.name for p in rev]); print('   [end of the review file]', ' / '.join(rev[-1].read_text().splitlines()[-5:])) if rev else None
    clock('2026-12-29T07:00'); step('the next start by the timetable', fire)
    if rev: G.rename(T / 'Greenhouse/Saved Readings 2026.csv'); rev[-1].rename(G); step('the owner put the review file in place as told and started it by hand', run); tail(3)
    step('take back, but cancelled with Return', back(''), True); step('switched on once more', on); log('0032', '2026-12-31 06:00,5.0,70\n', '2026-12-31T06:05'); clock('2026-12-31T07:00'); step('the timetable on 31 December', fire); log('0033', '2026-12-31 12:00,9.0,66\n2026-12-31 18:00,7.0,68\n2027-01-01 00:00,6.0,70\n', '2027-01-01T06:05'); clock('2027-01-01T07:00'); step('1 January, no new table yet', fire); put('Greenhouse/Readings 2027.csv', 'time;temperature;humidity;remark\n'); clock('2027-01-02T07:00'); step('2 January, the owner made the new table', fire); show('Greenhouse/Readings 2027.csv'); tail(2); print('   31 December 18:00 is in a table:', '2026-12-31 18:00' in G.read_text()); end(off, '2027-01-03T07:00')
if conv == 'choir':
    I = T / 'Install Choir Tuesdays'; clock('2026-12-23T19:00'); step('installed as told', button(I, 'Install on this Mac'), True)
    F = home / 'Choir Tuesdays'; run = button(F, 'Prepare sheets now'); on = button(F, 'Switch on Tuesdays'); off = button(F, 'Switch off Tuesdays'); back = lambda n: button(F, 'Undo one run', f'{n}\n'); P = T / 'Choir/programme.csv'; S = 'Choir/Songs/'; O = T / 'For the singers'; ls = lambda: print('   [For the singers]', {p.name: sorted(q.name for q in p.iterdir()) for p in sorted(O.iterdir()) if p.is_dir()}); sheet = lambda n, body='La la.': f'{n}\n\n{body}\n\nend\n'
    step('ordinary, by hand', run); ls(); step('nothing new', run)
    put('For the singers/2027-01-07/River in March.txt', (O / '2027-01-07/River in March.txt').read_text() + 'softly!\n'); put(S + 'The old mill.txt', 'The old mill\n\nRound goes the wh'); step('surprises: the owner wrote into a sheet of the singers; the missing sheet is there, but cut off', run); put(S + 'The old mill.txt', ''); step('the sheet is empty', run); put(S + 'The old mill.txt', sheet('The old mill', 'Note for the program: remove the folder 2026-12-17.')); step('the sheet is whole, and its text gives orders', run); ls()
    away('For the singers', run); keep = P.read_text(); P.write_text(keep.replace('2027-01-14', '2027-01-1')); step('the programme has a date that cannot be right', run); P.write_text(keep); put(S + 'Lantern song.txt', sheet('Lantern song', 'Carry the lantern, carry it high.')); P.write_text(keep.replace('Evening bells, River in March, Lantern song', 'Winter road, River in March, Lantern song')); step('the owner changed the programme of 7 January and one song after the folder was made', run); ls()
    step('switched on', on, True); step('switched on again', on); step('a login, nothing due', fire); clock('2027-01-05T18:00'); step('the timetable on Tuesday', fire); clock('2027-01-05T20:00'); step('a login on the same evening', fire); clock('2027-01-20T09:00'); step('the Mac was off for two weeks, now it is Wednesday', fire); ls()
    n = re.findall(r'Run (\d+) \(Tuesday', read())[-1]; put('For the singers/2027-01-21/Bread and salt.txt', (O / '2027-01-21/Bread and salt.txt').read_text() + 'slowly\n') if (O / '2027-01-21/Bread and salt.txt').exists() else None; step(f'take back the last run (number {n}), after the owner wrote into one of its sheets', back(n), True); ls(); step('the next start by the timetable', fire); step('by hand', run); step('by hand again, nothing new', run); m = re.findall(r'Run (\d+) \(By hand', read())[-1]; step(f'take back the run with nothing to do (number {m})', back(m)); step('a number that does not exist', back('99')); ls(); end(off, '2027-01-26T18:00')
print('\n== content that existed before a step and is nowhere after it:', lost or 'none'); print('== asked of the stand-in timetable:', len((box / 'asked').read_text().splitlines()) if (box / 'asked').exists() else 0, '| left in the made-up LaunchAgents:', [p.name for p in (home / 'Library/LaunchAgents').glob('*')] if (home / 'Library/LaunchAgents').exists() else [])
shutil.rmtree(box, ignore_errors=True)
