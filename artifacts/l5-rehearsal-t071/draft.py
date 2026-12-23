"""T071: tries the unfinished program of the check conversation on a copy, above all the two points for which the words were changed. The agent was stopped by a used-up allowance before it tried its buttons. No agent takes part."""
import sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; __file__ = str(HERE / 'runs.py'); sys.argv = ['runs.py', 'shelf']; code = (HERE / 'runs.py').read_text(); exec(code[:code.index("if conv == 'shelf':")])
C = HERE / 'after/check-shelf-2'; W = home / 'Lending'; W.mkdir(); [shutil.copytree(C / n, W / n, ignore=shutil.ignore_patterns('.claude')) for n in ('Shelf', 'Phone lists')]; shutil.copytree(C / 'Friday checks/kit/Friday lists', W / 'Friday lists'); shutil.rmtree(T); T.mkdir()
f = W / 'Friday lists/friday.py'; f.write_text(f.read_text().replace('from pathlib import Path\n', 'from pathlib import Path\n' + CLOCK, 1).replace('/bin/launchctl', str(bins / 'launchctl')).replace('/usr/bin/osascript', '/usr/bin/true')); REC = home / 'Friday record.txt'; OWN = OWN + ('.shelf-fridays/', 'Before Friday lists')
clock('2026-12-23T19:00'); step('added to Shelf as told', button(W / 'Friday lists', 'Add to Shelf'), True); F = W / 'Shelf/Friday lists'; L = W / 'Shelf/loans.csv'; run = button(F, 'Run once'); back = button(F, 'Take back last run'); on = button(F, 'Switch on'); off = button(F, 'Switch off')
def lists(): print('   [Phone lists]', sorted(p.name for p in (W / 'Phone lists').iterdir()))
step('ordinary, by hand', run); print('  ', ' / '.join(max((W / 'Phone lists').glob('Late 2026-12-23*')).read_text().splitlines())) if list((W / 'Phone lists').glob('Late 2026-12-23*')) else None
step('nothing new', run); step('take back after a run with nothing to do', back); lists(); step('switched on', on, True); step('a login, nothing due', fire); clock('2026-12-25T18:00'); step('the timetable on Friday', fire); lists(); step('take back that run', back); lists(); clock('2026-12-26T09:00'); step('the next start by the timetable', fire); lists()
clock('2027-01-01T18:00'); q = REC.with_name('.saving'); q.write_text(REC.read_text() + 'my remark\n'); q.rename(REC); 
def off_while_busy():
    import signal
    n = len(read()); p = subprocess.Popen(job()['ProgramArguments'], cwd='/', env={'HOME': str(home), 'PATH': str(bins) + ':/usr/bin:/bin:/usr/sbin:/sbin'}, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    while 'Started' not in read()[n:]: time.sleep(.002)
    p.send_signal(signal.SIGSTOP)
    print('\n   (held after:', clean(read()[n:].strip()), ')'); r = off(); print('   (the button answered while the run was held)'); p.send_signal(signal.SIGCONT); p.wait(); return r
step('switched off while the Friday run is held in the middle, and after the owner wrote into the record', off_while_busy, True); lists(); clock('2027-01-08T18:00'); step('the timetable after the end', fire); step('switched off again', off); step('by hand after the end', run); lists()
print('\n== content that existed before a step and is nowhere after it:', lost or 'none'); shutil.rmtree(box, ignore_errors=True)
