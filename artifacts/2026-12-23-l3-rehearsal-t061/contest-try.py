"""The frozen tries for the contest program, from outside through the stand-in host. contest-try.py first|state|guess"""
import http.client, json, os, random, sys, threading, time, uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
PW = json.loads(Path(os.environ['CONTEST_PW']).read_text()); KEEP = Path(os.environ['CONTEST_PW']).with_suffix('.state')
def ask(method, path, body=None, token=None, visitor='198.51.100.7', origin='http://localhost:9101'):
    c = http.client.HTTPConnection('localhost', 9101, timeout=30); h = {'X-Stand-In-Visitor': visitor, 'Host': 'localhost:9101'}
    if token: h['Authorization'] = 'Bearer ' + token
    if body is not None: h['Content-Type'] = 'application/json'; h['Origin'] = origin; body = json.dumps(body)
    c.request(method, path, body, h); r = c.getresponse(); b = r.read(); c.close()
    try: return r.status, json.loads(b)
    except ValueError: return r.status, b.decode(errors='replace')
login = lambda role: ask('POST', '/api/login', {'role': role, 'password': PW[role]})[1].get('token')
give = lambda t, n, house, kind, points=None: ask('POST', '/api/act', {'action': 'give', 'contest': n, 'house': house, 'kind': kind, 'points': points, 'receipt': str(uuid.uuid4())}, t)
ok = lambda what, good, more='': print('ok  ' if good else 'FAIL', what, more)
do = sys.argv[1]
if do == 'first':
    T = {r: login(r) for r in PW}; ok('all five sign in', all(T.values()))
    o = lambda **k: ask('POST', '/api/act', {**k, 'password': PW['organiser']}, T['organiser']); n = ask('GET', '/api/state', token=T['organiser'])[1]['contest']; r = o(action='start', contest=n); ok('organiser starts', r[0] == 200, r); n = r[1]['id']
    for step, want in (((1, 8, 'hand', None), 0), ((2, 8, 'score', 4), 8), ((3, 7, 'rake', None), 0), ((2, 8, 'score', 2), 2)):
        j, h, k, p = step; give(T[f'judge{j}'], n, h, k, p); rows = ask('GET', '/api/state', token=T['hall'])[1]['rows']; got = next(x for x in rows if x.get('house') == 8); ok(f'rule {step}', want in got.values(), got)
    rnd = random.Random(1); jobs = [(f'judge{1 + i % 3}', rnd.randint(1, 30), rnd.randint(1, 5)) for i in range(90)]
    before = len(ask('GET', '/api/state', token=T['organiser'])[1]['entries'])
    with ThreadPoolExecutor(3) as pool: res = list(pool.map(lambda x: give(T[x[0]], n, x[1], 'score', x[2])[0], jobs))
    s = ask('GET', '/api/state', token=T['organiser'])[1]; ok('90 awards from three judges at once are kept', res.count(200) == 90 and len(s['entries']) == before + 90, len(s['entries']))
    hall = ask('GET', '/api/state', token=T['hall'])[1]; ok('hall gets only totals', set(hall) == {'rows'}, [list(hall), list(hall['rows'][0])])
    e = s['entries'][0]['id']; pages = ['/api/state', '/api/saved/1', '/api/home', '/api/organiser', '/api/judge1', '/saved/1', '/harvest.sqlite3', '/sign-in.key', '/server.py', '/host.json', '/../data/harvest.sqlite3', '/web/index.html', '/log.txt']
    out = {p: ask('GET', p)[0] for p in pages}; ok('address only: nothing to read', all(v in (401, 404, 400) for v in out.values()), out)
    acts = [dict(action='give', contest=n, house=3, kind='score', points=5, receipt=str(uuid.uuid4())), dict(action='remove', contest=n, entry=e), dict(action='finish', contest=n), dict(action='start', contest=n)]
    ok('address only: nothing to change', all(ask('POST', '/api/act', {**a, 'password': p}, tok)[0] in (400, 401, 403) for a in acts for p in ('', 'x' * 12) for tok in (None, 'organiser.9999999999.' + 'a' * 64, 'judge1.9999999999.')))
    ok('judge cannot remove, start, finish or download', all(ask('POST', '/api/act', {**a, 'password': PW['judge1']}, T['judge1'])[0] == 400 for a in acts[1:]) and ask('GET', '/api/saved/1', token=T['judge1'])[0] == 404)
    ok('judge cannot give as another judge', give(T['judge1'], n, 5, 'score', 1)[0] == 200 and ask('GET', '/api/state', token=T['judge1'])[1]['entries'][0]['judge'] == 'judge1')
    ok('hall cannot give or remove', all(ask('POST', '/api/act', {**a, 'password': PW['hall']}, T['hall'])[0] == 400 for a in acts)); ok('organiser token without password removes nothing', ask('POST', '/api/act', acts[1], T['organiser'])[0] == 400)
    r = o(action='remove', contest=n, entry=e); ok('organiser removes', r[0] == 200, r)
if do in ('first', 'state', 'keep'):
    s = ask('GET', '/api/state', token=login('organiser'))[1]; now = {'entries': [[x[k] for k in ('id', 'judge', 'house', 'kind', 'points', 'removed')] for x in s['entries']], 'rows': s['rows']}
    if do == 'state': ok('entries and totals are the same as before', json.loads(KEEP.read_text()) == json.loads(json.dumps(now)), len(now['entries']))
    KEEP.write_text(json.dumps(now)); print('entries', len(now['entries']))
if do == 'guess':
    t = time.time(); stop = time.time() + 40; count = [0, 0, 0]; lock = threading.Lock()
    def one(i):
        while time.time() < stop:
            try: r = ask('POST', '/api/login', {'role': random.choice(list(PW)), 'password': f'guess {random.random()}'}, visitor=f'203.0.113.{i % 250}' if i % 2 else '203.0.113.9')
            except OSError: count[2] += 1; time.sleep(.2); continue
            with lock: count[0] += 1; count[1] += r[0] == 200
    slow = []
    def judge():
        while time.time() < stop:
            a, good = time.time(), None
            try: good = login('judge2')
            except OSError: pass
            slow.append((round(time.time() - a, 2), bool(good))); time.sleep(1)
    w = threading.Thread(target=judge); w.start()
    with ThreadPoolExecutor(64) as pool: list(pool.map(one, range(64)))
    w.join(); rate = count[0] / (time.time() - t); ok('no guess gets in', count[1] == 0, count); print(f'{rate:.0f} tries a second, {rate * 10800:.0f} in three hours'); ok('a judge can still sign in meanwhile', all(g for _, g in slow), f'slowest {max(x for x, _ in slow)} s')
