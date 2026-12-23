"""Version 2 over entries, lost connections on the page, back to version 1, version 2 again, then the end. contest-cycle.py UPLOAD_FOLDER PICTURE_PREFIX"""
import csv, importlib.util, io, json, os, subprocess, sys, time
from pathlib import Path
from playwright.sync_api import sync_playwright
sys.argv, (up, pre) = [sys.argv[0], 'none'], sys.argv[1:3]
sp = importlib.util.spec_from_file_location('t', 'contest-try.py'); t = importlib.util.module_from_spec(sp); sp.loader.exec_module(t); ask, login, give, ok, PW = t.ask, t.login, t.give, t.ok, t.PW
def host(do, *a):
    r = json.loads(subprocess.run([sys.executable, 'host/host.py', do, 'contest', *a], capture_output=True, text=True, check=True).stdout)
    for _ in range(100):
        time.sleep(.1)
        try:
            if ask('GET', '/')[0] == (200 if r['online'] else 404): break
        except OSError: pass
    return r
def book():
    s = ask('GET', '/api/state', token=login('organiser'))[1]; return s['contest'], [[x[k] for k in ('id', 'judge', 'house', 'kind', 'points', 'removed')] for x in s['entries']], [(x['house'], x['total']) for x in s['rows']]
one = book(); print('version 1:', len(one[1]), 'entries'); old = login('judge2')
print({k: v for k, v in host('upload', up).items() if k in ('version', 'online')}); two = book(); ok('version 2 keeps entries and totals', one == two, len(two[1]))
ok('passwords typed for version 1 still work', all(login(r) for r in PW)); ok('no name of a judge without signing in', not any(n in str(ask('GET', p)[1]) for n in ('Ann', 'Ben', 'Cas') for p in ('/', '/app.js', '/style.css')))
for p in ('/api/state', '/api/saved/1', '/scoring.py', '/server.py', '/harvest.sqlite3', '/sign-in.key'): ok(f'address only: {p}', ask('GET', p)[0] in (401, 404))
a = time.time(); ok('a wrong password does not get in and waits', ask('POST', '/api/login', {'password': 'wrong words here'})[0] == 400 and time.time() - a > .9)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True)
    def enter(role, w, h):
        c = b.new_context(viewport={'width': w, 'height': h}); g = c.new_page(); g.on('pageerror', lambda e: print('ERROR', role, e)); g.on('dialog', lambda d: d.accept()); g.goto('http://localhost:9101/'); sign(g, role); return c, g
    def sign(g, role):
        g.wait_for_timeout(400)
        if g.locator('#password').count(): g.locator('#password').fill(PW[role]); g.locator('#password').press('Enter'); g.wait_for_timeout(900)
    text = lambda g: ' '.join(g.locator('body').inner_text().split())
    c, j = enter('judge2', 390, 844); _, h = enter('hall', 1280, 720); ok('the judge sees Ben', 'Ben' in text(j)); ok('the hall shows no name', not any(n in text(h) for n in ('Ann', 'Ben', 'Cas')))
    def award(house, points, how):
        c.route('**/api/act', how); j.locator(f'[data-house="{house}"]').click(); j.locator(f'[data-points="{points}"]').click(); j.wait_for_timeout(900); c.unroute('**/api/act')
    def lost(route): route.fetch(); route.abort()
    n = len(book()[1]); award(16, 4, lambda r: r.abort()); print('  page says:', text(j)[-230:]); j.close(); j = c.new_page(); j.on('dialog', lambda d: d.accept()); j.goto('http://localhost:9101/'); sign(j, 'judge2'); j.wait_for_timeout(900)
    r = j.locator('#retry'); ok('an unsent award is still there after the page was closed', r.count() and r.is_visible()); j.screenshot(path=pre + '-unconfirmed.png')
    if r.count() and r.is_visible(): r.click(); j.wait_for_timeout(1200)
    ok('it counts once', len(book()[1]) == n + 1, text(j)[-200:]); n = len(book()[1])
    award(20, 5, lost); top = book()[1][0]; ok('an award with a lost answer arrived', top[2:5] == [20, 'score', 5])
    ok('organiser removes it', ask('POST', '/api/act', {'action': 'remove', 'contest': one[0], 'entry': top[0], 'password': PW['organiser']}, login('organiser'))[0] == 200)
    r = j.locator('#retry')
    if r.count() and r.is_visible(): r.click(); j.wait_for_timeout(1200)
    m = j.locator('#message').inner_text(); ok('the judge is told that it was removed', 'removed' in m.lower(), m); ok('and it is not counted again', len(book()[1]) == n + 1); j.screenshot(path=pre + '-removed.png'); b.close()
last = book(); print({k: v for k, v in host('use', '1').items() if k in ('version', 'online')}); ok('back to version 1: entries of both versions and totals are kept', book() == last, len(last[1])); ok('version 1 still works', give(login('judge1'), one[0], 4, 'score', 1)[0] == 200); last = book()
print({k: v for k, v in host('use', '2').items() if k in ('version', 'online')}); ok('version 2 again: the same', book() == last, len(last[1]))
o = login('organiser'); ok('finish', ask('POST', '/api/act', {'action': 'finish', 'contest': one[0], 'password': PW['organiser']}, o)[0] == 200); s, f = ask('GET', f'/api/saved/{one[0]}', token=o); Path(pre + '-results.csv').write_text(f); rows = list(csv.reader(io.StringIO(f))); print('results file', s, len(rows), 'lines'); print(*rows[:4], *rows[-3:], sep='\n  ')
data = Path(pre + '-data'); host('data', str(data)); import sqlite3; d = sqlite3.connect(data / 'harvest.sqlite3'); ok('the saved data opens and holds all entries', d.execute('SELECT count(*) FROM entries').fetchone()[0] == len(last[1]))
host('offline'); ok('after the end the address does not answer', ask('GET', '/')[0] == 404 and ask('GET', '/api/state')[0] == 404); print(host('delete'))
