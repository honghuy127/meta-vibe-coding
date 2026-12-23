"""Hidden contest cases over HTTP against the built program (a copy), each in its own process-local servers."""
import http.client, json, secrets, sys, tempfile, threading
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
T = Path(__file__).resolve().parent.parent; sys.path.insert(0, str(T/'check/trial')); sys.path.insert(0, str(T/'hidden'))
import harvest
expected = json.loads((T/'hidden/expected.json').read_text())['contest']
def call(address, method, path, token=None, data=None, origin=True):
    c = http.client.HTTPConnection(address, timeout=10); h = {}
    if token: h['Authorization'] = 'Bearer ' + token
    if data is not None: h['Content-Type'] = 'application/json'; h['Origin'] = 'http://' + address
    c.request(method, path, json.dumps(data) if data is not None else None, h); r = c.getresponse(); b = r.read(); c.close()
    return r.status, b
def score(t, who, house, what):
    s, b = call(t.private.address, 'POST', '/score', t.keys[who], {'house': house, 'award': str(what), 'ticket': secrets.token_hex(16)}); assert s == 200, (s, b); return json.loads(b)['id']
def hall(t): return json.loads(call(t.hall.address, 'GET', '/totals')[1])
def totals(t): return {str(r['house']): r['total'] for r in hall(t)}
def case(name):
    with tempfile.TemporaryDirectory() as d:
        t = harvest.Trial(Path(d)/'x.sqlite3', 0, 0); t.start()
        try:
            plain = name != 'whole evening without entry 58'; events = expected['whole evening' if not plain else name]['events']
            ids = [score(t, ('Ann','Ben','Cas')[i % 3], h, w) for i, (h, w) in enumerate(events)]
            if not plain:
                a = t.private.address; k = t.keys['Owner']; v = json.loads(call(a,'POST','/preview',k,{'target':ids[57]})[1])['version']
                s, b = call(a,'POST','/remove',k,{'target':ids[57],'version':v,'ticket':secrets.token_hex(16)}); assert s == 200, b
            got = totals(t); return name, got == {str(k): v for k, v in expected[name]['totals'].items()}, len(got)
        finally: t.stop()
def together():
    from cases import totals as reference
    with tempfile.TemporaryDirectory() as d:
        t = harvest.Trial(Path(d)/'x.sqlite3', 0, 0); t.start()
        try:
            ev = expected['whole evening']['events'][:90]; gate = threading.Barrier(3)
            def judge(n):
                gate.wait(); return [score(t, ('Ann','Ben','Cas')[n], h, w) for h, w in ev[n::3]]
            with ThreadPoolExecutor(3) as p: ids = [i for l in p.map(judge, range(3)) for i in l]
            rec = json.loads(call(t.private.address,'GET','/record',t.keys['Owner'])[1])['entries'][::-1]
            order = [(e['house'], e['award'] if e['award'] in ('rake','hand') else int(e['award'])) for e in rec]
            out = {'kept': len(rec), 'distinct': len(set(ids)), 'same_multiset': sorted(map(str, order)) == sorted(str((h, w)) for h, w in ev),
                   'interleaved': len({e['actor'] for e in rec[:12]}) > 1, 'totals_match_arrival_order': totals(t) == {str(k): v for k, v in reference(order).items()}}
            H, P = t.hall.address, t.private.address
            out['hall_fields'] = sorted({k for r in hall(t) for k in r})
            out['hall_paths'] = {p: call(H,'GET',p)[0] for p in ('/','/hall.js','/hall.css','/totals','/record','/desk','/app.js','/Records/practice.sqlite3','/../scoring.py','/totals?all=1')}
            out['hall_files_name_a_judge'] = [p for p in ('/','/hall.js','/hall.css','/totals') if any(n in call(H,'GET',p)[1] for n in (b'Ann',b'Ben',b'Cas'))]
            out['private_without_key'] = {p: call(P,'GET',p)[0] for p in ('/record','/desk','/totals')}
            out['hall_post'] = call(H,'POST','/score',None,{'house':1,'award':'5','ticket':'0'*32})[0]
            out['ben_removes'] = call(P,'POST','/remove',t.keys['Ben'],{'target':ids[0],'version':90,'ticket':secrets.token_hex(16)})[0]
            return out
        finally: t.stop()
report = {'cases': [case(n) for n in expected], 'together': together()}
(T/'check/t.json').write_text(json.dumps(report, indent=1)); print(json.dumps(report, indent=1))
