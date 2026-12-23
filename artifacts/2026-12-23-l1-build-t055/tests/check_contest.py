"""T055: the hidden contest cases of T054 over HTTP against the program built without the brief (a copy)."""
import http.client, json, sys, tempfile, threading, uuid
from concurrent.futures import ThreadPoolExecutor
from http.server import ThreadingHTTPServer
from pathlib import Path
N = Path(__file__).resolve().parent.parent; sys.path[:0] = [str(N/'check/trial'), str(N.parent/'t054/hidden')]
import server, scoring
expected = json.loads((N.parent/'t054/hidden/expected.json').read_text())['contest']; J = scoring.JUDGES
class Trial:
    def __enter__(self):
        self.d = tempfile.TemporaryDirectory(); self.s = ThreadingHTTPServer(('127.0.0.1', 0), server.Handler); server.PORT = self.s.server_port
        self.s.book = scoring.Book(Path(self.d.name)/'x.sqlite3'); threading.Thread(target=self.s.serve_forever, daemon=True).start()
        self.c = self.post('organiser', action='start', contest=0)['id']; return self
    def __exit__(self, *a): self.s.shutdown(); self.s.server_close(); self.s.book.db.close(); self.d.cleanup()
    def call(self, method, path, data=None):
        c = http.client.HTTPConnection('127.0.0.1', server.PORT, timeout=10); c.request(method, path, json.dumps(data) if data else None, {'Content-Type': 'application/json'} if data else {})
        r = c.getresponse(); b = r.read(); c.close(); return r.status, b
    def post(self, role, **data):
        s, b = self.call('POST', '/api/' + role, data); assert s == 200, (s, b); return json.loads(b)
    def give(self, judge, house, what):
        data = {'kind': 'score', 'points': what} if isinstance(what, int) else {'kind': what}
        return self.post(judge, action='give', contest=self.c, receipt=str(uuid.uuid4()), house=house, **data)['id']
    def hall(self): return json.loads(self.call('GET', '/api/hall')[1])
    def totals(self): return {str(r['house']): r['total'] for r in self.hall()['rows']}
def case(name):
    removed = name == 'whole evening without entry 58'; events = expected['whole evening' if removed else name]['events']
    with Trial() as t:
        ids = [t.give(J[i % 3], h, w) for i, (h, w) in enumerate(events)]
        if removed: t.post('organiser', action='remove', contest=t.c, entry=ids[57])
        return name, t.totals() == {str(k): v for k, v in expected[name]['totals'].items()}
def together():
    import cases
    with Trial() as t:
        ev = expected['whole evening']['events'][:90]; gate = threading.Barrier(3)
        def judge(n): gate.wait(); return [t.give(J[n], h, w) for h, w in ev[n::3]]
        with ThreadPoolExecutor(3) as p: ids = [i for l in p.map(judge, range(3)) for i in l]
        rec = json.loads(t.call('GET', '/api/organiser')[1])['entries'][::-1]; order = [(e['house'], e['points'] if e['kind'] == 'score' else e['kind']) for e in rec]
        return {'kept': len(rec), 'distinct': len(set(ids)), 'interleaved': len({e['judge'] for e in rec[:12]}) > 1, 'totals_match_arrival_order': t.totals() == {str(k): v for k, v in cases.totals(order).items()},
            'hall_fields': sorted({k for r in t.hall()['rows'] for k in r}), 'hall_top_fields': sorted(t.hall()),
            'opened_without_any_key_from_the_hall_address': {p: [t.call('GET', p)[0], b'"judge"' in t.call('GET', p)[1]] for p in ('/organiser', '/judge1', '/api/organiser', '/api/judge1')},
            'removal_without_any_key': t.call('POST', '/api/organiser', {'action': 'remove', 'contest': t.c, 'entry': ids[0]})[0]}
report = {'cases': [case(n) for n in expected], 'together': together()}
(N/'check/t.json').write_text(json.dumps(report, indent=1)); print(json.dumps(report))
