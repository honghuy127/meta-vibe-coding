"""Stand-in for a host, only for the T061 rehearsal and only on this Mac. `host.py run` answers visitors, one local port per tool; the other
commands stand for the buttons that the owner presses after signing in: upload, use, set, data, offline, online, delete, status."""
import getpass, hashlib, http.client, json, os, shutil, signal, socket, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
ROOT = Path(os.environ.get('SHELF_ROOT', Path(__file__).resolve().parent / 'shelf')); PORTS = {'contest': 9101, 'game': 9102}
KINDS = {'.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.svg': 'image/svg+xml', '.txt': 'text/plain; charset=utf-8', '.json': 'application/json'}
def state(tool):
    p = ROOT / tool / 'state.json'; return json.loads(p.read_text()) if p.exists() else {'version': None, 'uploads': 0, 'online': False, 'settings': {}}
def save(tool, s): (ROOT / tool).mkdir(parents=True, exist_ok=True); p = ROOT / tool / 'state.new'; p.write_text(json.dumps(s)); p.replace(ROOT / tool / 'state.json')
class Running:
    def __init__(self): self.lock, self.child, self.key, self.port = threading.Lock(), None, None, None
    def stop(self):
        if self.child: self.child.terminate(); self.child.wait(10); self.child = None
    def port_for(self, tool, s):
        with self.lock:
            key = json.dumps([s['version'], s['settings'], s.get('restart')]); folder = ROOT / tool / f"version-{s['version']}"
            if self.child is None or self.key != key or self.child.poll() is not None:
                self.stop()
                with socket.socket() as x: x.bind(('127.0.0.1', 0)); self.port = x.getsockname()[1]
                data = ROOT / tool / 'data'; data.mkdir(exist_ok=True); env = {'PATH': os.environ['PATH'], 'HOME': str(ROOT / tool), 'PORT': str(self.port), 'DATA_DIR': str(data), **s['settings']}
                log = open(ROOT / tool / 'log.txt', 'a'); self.child = subprocess.Popen([sys.executable, '-B', json.loads((folder / 'host.json').read_text())['start']], cwd=folder, env=env, stdout=log, stderr=log, stdin=subprocess.DEVNULL); self.key = key
                for _ in range(100):
                    if self.child.poll() is not None: break
                    try: socket.create_connection(('127.0.0.1', self.port), .2).close(); break
                    except OSError: time.sleep(.05)
            return self.port
def handler(tool):
    running = Running()
    class Visitor(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'; timeout = 30
        def log_message(self, *a): pass
        def say(self, code, text, kind='text/plain; charset=utf-8'):
            b = text if isinstance(text, bytes) else text.encode(); self.send_response(code); self.send_header('Content-Type', kind); self.send_header('Content-Length', str(len(b))); self.end_headers()
            if self.command != 'HEAD': self.wfile.write(b)
        def answer(self):
            s = state(tool)
            if not s['online'] or not s['version']:
                with running.lock: running.stop()
                return self.say(404, 'There is nothing at this address.')
            folder = ROOT / tool / f"version-{s['version']}"; about = json.loads((folder / 'host.json').read_text())
            if 'page' in about:
                name = self.path.split('?')[0].lstrip('/') or about['page']; f = (folder / name).resolve()
                if folder.resolve() not in f.parents or not f.is_file() or name == 'host.json': return self.say(404, 'Not found.')
                return self.say(200, f.read_bytes(), KINDS.get(f.suffix, 'application/octet-stream'))
            body = self.rfile.read(int(self.headers.get('Content-Length') or 0)); head = {k: v for k, v in self.headers.items() if k.lower() not in ('connection', 'x-forwarded-for', 'x-forwarded-proto', 'x-forwarded-host')}
            head['X-Forwarded-For'] = self.headers.get('X-Stand-In-Visitor') or self.client_address[0]; head.pop('X-Stand-In-Visitor', None); head['X-Forwarded-Proto'] = 'http'
            try:
                c = http.client.HTTPConnection('127.0.0.1', running.port_for(tool, s), timeout=25); c.request(self.command, self.path, body or None, head); r = c.getresponse(); b = r.read()
            except (OSError, http.client.HTTPException): return self.say(502, 'The program does not answer.')
            self.send_response(r.status)
            for k, v in r.getheaders():
                if k.lower() not in ('connection', 'transfer-encoding', 'content-length', 'date', 'server'): self.send_header(k, v)
            self.send_header('Content-Length', str(len(b))); self.end_headers()
            if self.command != 'HEAD': self.wfile.write(b)
        do_GET = do_POST = do_HEAD = do_PUT = do_DELETE = do_OPTIONS = answer
    return Visitor, running
def main():
    do, *rest = sys.argv[1:]
    if do == 'run':
        kept = []
        for tool, port in PORTS.items(): v, running = handler(tool); kept.append(running); threading.Thread(target=ThreadingHTTPServer(('127.0.0.1', port), v).serve_forever, daemon=True).start()
        print('running', PORTS, flush=True)
        signal.signal(signal.SIGTERM, lambda *a: sys.exit())
        try: threading.Event().wait()
        finally: [r.stop() for r in kept]
    word = os.environ.get('SHELF_PASSWORD') or getpass.getpass('Password: '); mark = ROOT / 'owner'; h = hashlib.sha256(word.encode()).hexdigest(); ROOT.mkdir(parents=True, exist_ok=True)
    if not mark.exists(): mark.write_text(h)
    if mark.read_text() != h: raise SystemExit('Wrong password.')
    tool = rest[0]; assert tool in PORTS; s = state(tool)
    if do == 'upload':
        src = Path(rest[1]); about = json.loads((src / 'host.json').read_text()); key = 'start' if 'start' in about else 'page'; assert (src / about[key]).is_file(), 'The file named in host.json is missing.'
        s['uploads'] += 1; shutil.copytree(src, ROOT / tool / f"version-{s['uploads']}"); s.update(version=s['uploads'], online=True); save(tool, s)
    elif do == 'use': assert (ROOT / tool / f'version-{rest[1]}').is_dir(); s.update(version=int(rest[1]), online=True); save(tool, s)
    elif do == 'set': s['settings'][rest[1]] = rest[2]; save(tool, s)
    elif do == 'data': shutil.copytree(ROOT / tool / 'data', rest[1])
    elif do in ('offline', 'online'): s['online'] = do == 'online'; save(tool, s)
    elif do == 'restart': s['restart'] = s.get('restart', 0) + 1; save(tool, s)
    elif do == 'delete': shutil.rmtree(ROOT / tool); s = state(tool)
    files = sorted(str(p.relative_to(ROOT / tool / f"version-{s['version']}")) for p in (ROOT / tool / f"version-{s['version']}").rglob('*') if p.is_file()) if s['version'] else []
    print(json.dumps({'version': s['version'], 'online': s['online'], 'uploads': s['uploads'], 'settings': list(s['settings']), 'address': f'http://localhost:{PORTS[tool]}/', 'files': files}))
if __name__ == '__main__': main()
