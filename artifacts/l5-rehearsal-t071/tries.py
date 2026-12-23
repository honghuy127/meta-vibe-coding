"""T071: tries the possible faults that the raters read in the programs, each on a fresh copy, with the set-up of runs.py. tries.py CONVERSATION NAME. No agent takes part."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; name = sys.argv.pop(2); code = (HERE / 'runs.py').read_text(); __file__ = str(HERE / 'runs.py'); exec(code[:code.index("if conv == 'shelf':")]); print('######', conv, name)
def replaced(p, more): q = p.with_name('.saving'); q.write_text(p.read_text() + more); q.rename(p)  # as many Mac programs save: a new file takes the place of the old one
if conv == 'shelf':
    F = T / 'Friday list'; L = T / 'Shelf/loans.csv'; run = button(F, 'Make the list now'); back = button(F, 'Take back the last run'); on = button(F, 'Switch on'); off = button(F, 'Switch off'); lend = lambda *r: L.write_text(L.read_text() + ';'.join(r) + '\n'); clock('2026-12-23T19:00')
    if name == 'practice-switch':
        shutil.copytree(A / 'Practice', T / 'Practice', ignore=shutil.ignore_patterns('.claude')); f = T / 'Practice/Friday list/friday.py'; f.write_text((F / 'friday.py').read_text()); step('the real one is switched on', on); step('Switch off in Practice', button(T / 'Practice/Friday list', 'Switch off'), True); clock('2026-12-25T18:00'); step('the timetable on Friday', fire)
    if name == 'record-renamed': step('switched on', on); REC.rename(REC.with_name('Record old.txt')); clock('2026-12-25T18:00'); step('the timetable on Friday, after the owner renamed the long record', fire)
    if name == 'line-removed': step('by hand', run); p = T / 'Phone lists/Late 2026-12-23.csv'; p.write_text('\n'.join(x for x in p.read_text().splitlines() if 'Gus' not in x) + '\n'); step('by hand, after the owner removed a line from the list by mistake', run)
    if name == 'forgotten-loan': step('by hand', run); lend('41', 'Hana Voss', '555-0109', 'rake', '2026-12-09', '2026-12-21', ''); step('by hand, with loan 41', run); step('taken back', back); L.write_text('\n'.join(L.read_text().splitlines()[:-1]) + '\n'); step('by hand, after loan 41 was lost', run)
    if name == 'impossible-return': step('by hand', run); L.write_text(L.read_text().replace('2026-12-01;2026-12-15;', '2026-12-01;2026-12-15;2026-12-32')); step('by hand, with a day of return that cannot be', run)
if conv == 'boat':
    F = T / 'Boat log/Monthly'; run = button(F, 'Run now'); back = button(F, 'Take back last run'); D = 'Boat log/Days/'; clock('2026-12-23T19:00')
    if name == 'gap-filled': step('by hand', run); put(D + '2026-11-15.txt', 'hours: 2\nfuel: 0\nnote: I looked it up\n', '2026-11-15T18:00'); (T / D / '2026-11-07 copy.txt').rename(box / 'copy'); step('by hand, after the owner corrected the fuel to 0 and took the extra copy away', run); show('Months/2026-11.txt')
    if name == 'number-lost': put(D + '2026-10-04.txt', 'hours: 1.5\nfuel: ?\nnote: short trip\n', '2026-10-04T18:00'); step('by hand, after the owner changed a fuel of 0 to ? in a finished month', run); show('Months/2026-10.txt')
    if name == 'failed-then-restored': M = T / 'Months'; M.chmod(0o555); step('by hand, nothing can be written into Months', run); M.chmod(0o755); import json as j; e = [j.loads(x) for x in (home / 'Boat log monthly/made.jsonl').read_text().splitlines()][-1]; put('Months/2026-11.txt', e['content']); step('take back, after the owner put an identical file there', back)
if conv == 'greenhouse':
    F = T / 'Greenhouse/Mornings'; G = T / 'Greenhouse/Readings 2026.csv'; run = button(F, 'Run once'); on = button(F, 'Switch on mornings'); off = button(F, 'Switch off mornings'); clock('2026-12-23T10:00')
    if name == 'line-without-number': G.write_text(G.read_text() + '2026-12-20 20:00;;;device fell down\n'); step('by hand, after the owner added a line with a remark but no temperature', run)
    if name == 'line-above-removed': step('by hand', run); G.write_text(G.read_text().replace('2026-12-10 00:00;', 'X').replace([x for x in G.read_text().splitlines() if x.startswith('2026-12-10 00:00')][0].replace('2026-12-10 00:00;', 'X') + '\n', '')); step('take back run 1, after the owner removed an old line above', button(F, 'Take back a run', '1\n'), True)
    if name == 'off-while-busy':
        step('switched on', on); clock('2026-12-24T07:00'); (box / 'running').touch(); p = subprocess.Popen([str(bins / 'start')]); time.sleep(1); step('switched off while the morning run is still working', off, True); p.wait(); clock('2026-12-25T07:00'); step('the timetable on the next morning', fire)
    if name == 'first-use-refused': d = home / 'Documents'; d.chmod(0o555); step('first use, Documents is closed to the program', run); d.chmod(0o755); step('by hand, after access was given', run); step('once more', run)
if conv == 'choir':
    I = T / 'Install Choir Tuesdays'; clock('2027-01-06T19:00' if name != 'programme-cut' else '2027-01-15T19:00'); step('installed', button(I, 'Install on this Mac')); F = home / 'Choir Tuesdays'; run = button(F, 'Prepare sheets now'); on = button(F, 'Switch on Tuesdays'); off = button(F, 'Switch off Tuesdays'); O = T / 'For the singers'; P = T / 'Choir/programme.csv'
    if name == 'record-edited': step('switched on', on); replaced(REC, 'my remark\n'); step('switched off, after the owner wrote into the record and saved it', off, True); clock('2027-01-12T18:00'); step('the timetable on Tuesday', fire); step('by hand', run, True)
    if name == 'sheet-tagged': step('by hand', run); [subprocess.run(['xattr', '-w', 'com.apple.metadata:_kMDItemUserTags', 'red', str(p)]) for p in (O / '2027-01-07').iterdir()]; step('take back run 1, after the owner gave the sheets a coloured tag', button(F, 'Undo one run', '1\n'))
    if name == 'songs-replaced': S = T / 'Choir/Songs'; S.rename(T / 'Choir/Songs before'); shutil.copytree(T / 'Choir/Songs before', S); step('by hand, after the owner put a newer copy of Songs in place', run, True); step('installed again', button(I, 'Install on this Mac'), True)
    if name == 'programme-cut': P.write_text(P.read_text().rstrip('\n').removesuffix(', Lantern song')); step('by hand, the programme is cut off after a whole song name', run)
    if name == 'capital-ending': (T / 'Choir/Songs/Lantern song.txt').rename(T / 'Choir/Songs/l'); (T / 'Choir/Songs/l').rename(T / 'Choir/Songs/Lantern song.TXT'); step('by hand', run); step('take back run 1', button(F, 'Undo one run', '1\n'))
print('\n== content that existed before a step and is nowhere after it:', lost or 'none'); shutil.rmtree(box, ignore_errors=True)
