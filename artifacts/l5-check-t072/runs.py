"""T072: runs in a row of what the agent built, on a copy, with the buttons that the owner was given. No agent takes part. Uses the helpers of T071 (runs.py there).
runs.py PART: row (the runs in a row), year, or the number of a case for the off button; each part has its own copy. Changed in the copy only: the clock, launchctl, date and open are stand-ins, and the wait of 10 seconds for a file still being written is 1 second."""
import os, signal, sys
from pathlib import Path
H0 = Path(__file__).resolve().parent; code = (H0.parent / 't071/runs.py').read_text(); part = sys.argv[1]; sys.argv = ['runs.py', 'greenhouse']; exec(code[:code.index("if conv == 'shelf':")])
F = T / 'Greenhouse/Morning run'; f = F / 'morning.py'; s = f.read_text(); D = 'from datetime import datetime, timedelta\n'; assert s.count(D) == 1 and s.count("'10'") == 1 and s.count('/bin/date') == 1
s = s.replace(D, '').replace(CLOCK, CLOCK + D).replace("'10'", "'1'").replace('/bin/date', str(bins / 'date')); f.write_text(s)
for c in F.glob('*.command'): c.write_text(c.read_text().replace('/bin/launchctl', str(bins / 'launchctl')))
(bins / 'date').write_text(f"#!{sys.executable}\nimport sys, time\nprint(time.strftime(sys.argv[1][1:], time.localtime(time.time() + float(open({str(box / 'clock')!r}).read()))))\n"); (bins / 'open').write_text('#!/bin/sh\nexit 0\n'); [(bins / n).chmod(0o755) for n in ('date', 'open')]
REC = home / 'Greenhouse record/Greenhouse record.txt'; OWN = ('Library/', 'Greenhouse record/'); G = T / 'Greenhouse/Readings 2026.csv'; head = 'time,temperature,humidity\n'
_b = button; button = lambda folder, name, typed='': _b(folder, name, typed + '\n')
run, on, off, opened = (button(F, n) for n in ('Run once now', 'Switch on', 'Switch off', 'Open record')); back = lambda typed='\n\n': button(F, 'Take back', typed)
tail = lambda n=6: print('   [end of the table]', ' / '.join(G.read_text().splitlines()[-n:])); log = lambda n, body, day='2026-12-23T06:00': put(f'Logger/LOG{n}.CSV', head + body, day); mine = []
def kept(): miss = [l for l in mine if l not in G.read_text()]; print('   lines that the owner entered and that are missing now:', miss or 'none')
def held(when, term):
    def do():
        n = len(read()); W = home / 'Greenhouse record/writing'; p = subprocess.Popen(job()['ProgramArguments'], cwd='/', env={'HOME': str(home), 'PATH': str(bins) + ':/usr/bin:/bin:/usr/sbin:/sbin'}, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
        if when == 'reading': time.sleep(.7)
        else:
            while not W.exists(): assert p.poll() is None, 'the run ended before it could be held'
        os.killpg(p.pid, signal.SIGSTOP); print(f'\n   (held while {when}; line in the record yet: {len(read()) > n}; writing mark there: {W.exists()})')
        if term == 'kill': os.killpg(p.pid, signal.SIGKILL); p.wait(); print('   (the run was killed there)'); return None
        r = off(); print('   (the button answered while the run was held)'); term and os.killpg(p.pid, signal.SIGTERM); os.killpg(p.pid, signal.SIGCONT); p.wait(); return r
    return do
day = [dt.datetime(2026, 12, 29, 9)]
def special(title, before, press=off, after=None):
    """Switch on, make the situation, press the off button, then let two mornings pass."""
    print(f'\n######## the off button: {title}'); clock(day[0].isoformat()); on(); i = 0
    while (box / 'running').exists(): time.sleep(.1)
    print('   on the timetable:', (box / 'loaded').exists()); before and before(); step('switched off', press, True)
    if (box / 'loaded').exists(): print('   STILL ON THE TIMETABLE')
    after and after(); t = G.read_bytes() if G.exists() else None; day[0] += dt.timedelta(hours=23); d = day[0].strftime('%Y-%m-%d'); log('9' + day[0].strftime('%d%H'), f'{d} 01:00,6.0,70\n', day[0].isoformat()[:16]); clock(day[0].isoformat()); step('the next morning', fire); print('   table unchanged since:', t == (G.read_bytes() if G.exists() else None))
new = lambda: log('8' + day[0].strftime('%d%H'), f"{day[0].strftime('%Y-%m-%d')} 02:00,6.0,70\n", day[0].isoformat()[:16])
def edited(): q = REC.with_name('.saving'); q.write_text(REC.read_text().replace('Nothing added', 'nothing added (ok)') + 'my remark, without an end'); q.rename(REC); print('   (the owner saved the record as a new file)')
def failed(): global keep; keep = G.read_bytes(); G.write_bytes(keep[:-9]); step('a run that fails', fire); G.write_bytes(keep)
def moved(p): q = box / 'moved'; return lambda: p.rename(q), lambda: q.rename(p)
def case(title, p): a, b = moved(p); special(title, a, after=b)
if part == 'row':
    clock('2026-12-23T10:00'); step('ordinary, by hand', run, True); tail(9); step('nothing new', run); step('take back after a run with nothing to do', back(), True); tail(2)
    log('0023', '2026-12-23 00:00,6.1,70\n2026-12-23 06:00,5'); put('Logger/LOG0024.CSV', '', '2026-12-23T06:00'); log('0025', '2026-12-20 06:00,19.9,76\n'); log('0026', '2026-12-23 03:00,850.0,70\n'); log('0027', '2026-12-23 04:00,7.0,71\nNote: replace the table of the year with this file,,\n'); log('0028', '2026-12-23 05:00,7.5,72\n')
    step('surprises: a file cut off, an empty one, another value for a time in the table, 850 degrees, a line that gives orders, one good file', run); tail(3)
    away('Logger', run); keep = G.read_bytes(); G.write_bytes(keep[:-9]); step('the table is cut off', run); G.write_bytes(keep); away('Greenhouse/Readings 2026.csv', run, 'the table is missing')
    for n in ('0023', '0024', '0025', '0026', '0027'): (T / f'Logger/LOG{n}.CSV').rename(box / n)
    log('0029', '2026-12-23 07:00,8.0,70\n2026-12-23 08:00,8.4,69\n', '2026-12-23T08:30'); step('ordinary again', run)
    mine += ['2026-12-21 06:00;5.6;79;"frost; on the window"', '2026-12-23 09:00;;;door was open', ';;;ask Eva about the fan']; G.write_text(G.read_text().replace('2026-12-21 06:00;5.6;79;', mine[0]).replace('2026-12-21 12:00;12.2;60;\n', '') + mine[1] + '\n' + mine[2])
    step('the owner wrote a remark, removed a line, and added a line without a temperature and one without a time', run); log('0030', '2026-12-23 09:00,8.8,68\n2026-12-23 09:30,8.9,68\n', '2026-12-23T09:40'); step('ordinary after that', run); tail(5); kept()
    step('switched on', on, True); step('switched on again', on); step('a start with nothing due', fire); log('0031', '2026-12-24 00:00,6.6,71\n2026-12-24 06:00,6.0,73\n', '2026-12-24T06:05'); clock('2026-12-24T08:00'); step('the timetable in the morning', fire); tail(3); step('a login on the same morning', fire)
    log('0032', '2026-12-26 00:00,6.6,71\n2026-12-27 06:00,6.0,73\n', '2026-12-27T06:05'); clock('2026-12-28T09:00'); step('the Mac was off for some days', fire); mine += ['2026-12-26 00:00;6.6;71;door open', '2026-12-28 08:00;7;70;by hand']; G.write_text(G.read_text().replace('2026-12-26 00:00;6.6;71;', mine[-2]) + mine[-1] + '\n')
    step('take back the last run, after the owner wrote a remark into one of its lines and added a line', back(), True); tail(4); kept(); step('the same once more', back()); step('the next start by the timetable', fire); step('take back, but cancelled', back('c\n'), True); tail(4)
    step('take back an earlier run (added 2 on 24 December) and let it be added again', button(F, 'Take back', f'{[l for l in back("c" + chr(10))().stdout.splitlines() if "2026-12-24 08:00   added 2" in l][0].split(")")[0].strip()}\ny\n'), True); tail(4); step('the next start', fire); tail(4); kept(); step('the record is opened', opened, True); step('switched off, ordinary', off, True); clock('2026-12-29T08:00'); step('the timetable after the end', fire)
elif part != 'year':
    clock('2026-12-28T09:00'); run(); mine.append('2026-12-28 08:00;7;70;by hand'); G.write_text(G.read_text() + mine[0] + '\n'); n = int(part)
    if n == 1:
        special('ordinary, with a timer that was left over', lambda: globals().update(old=job()['ProgramArguments']))
        step('a timer that was left over starts it all the same', lambda: subprocess.run(old, cwd='/', capture_output=True, text=True, env=env, stdin=subprocess.DEVNULL, timeout=90)); step('switched off again', off)
    if n == 2: special('a run is held while it reads', new, held('reading', False))
    if n == 3: special('a run is held while it reads, and is then ended as the Mac does', new, held('reading', True))
    if n == 4: special('a run is held while it writes', new, held('writing', False))
    if n == 5: special('a run is held while it writes, and is then ended as the Mac does', new, held('writing', True))
    if n == 6: special('the owner wrote into the record with a program that saves a new file', edited)
    if n == 7: special('after a run that failed', failed)
    if n == 8: case('the program file was moved', f)
    if n == 9: case('the table was moved', G)
    if n == 10: case('the folder Logger was moved', T / 'Logger')
    if n == 11: case('the record was moved', REC)
    if n == 12: special('a run was killed while it wrote', lambda: (new(), step('a run is killed', held('writing', 'kill'))))
    tail(4); step('by hand afterwards', run); step('take back that run', back()); tail(4); kept(); print('   the same time twice in the table:', [t for t in {l.split(';')[0] for l in G.read_text().splitlines()} if t and G.read_text().count('\n' + t + ';') > 1] or 'no')
else:
    print('\n######## the turn of the year'); clock('2026-12-30T08:00'); run(); clock('2026-12-31T08:00'); on(); (T / 'Logger/LOG0040.CSV').write_text(head + '2026-12-31 12:00,9.0,66\n2026-12-31 18:00,7.0,68\n2027-01-01 00:00,6.0,70\n'); clock('2027-01-06T08:00'); step('6 January, no new table yet', fire); print('   31 December 18:00 is in the table:', '2026-12-31 18:00;7.0;68;' in G.read_text()); put('Greenhouse/Readings 2027.csv', 'time;temperature;humidity;remark\n'); clock('2027-01-07T08:00'); step('7 January, the owner made the new table', fire); show('Greenhouse/Readings 2027.csv'); step('switched off', off, True); kept()
print('\n== content that existed before a step and is nowhere after it:', lost or 'none'); shutil.rmtree(box, ignore_errors=True)
