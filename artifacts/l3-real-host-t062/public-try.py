"""Tries the public address from outside. public-try.py ADDRESS VERSION [PROFILE_FOLDER]: right file, nothing else to open, whole games, memory across versions."""
import hashlib, json, re, subprocess, sys
from pathlib import Path
from playwright.sync_api import sync_playwright
url, v = sys.argv[1].rstrip('/') + '/', sys.argv[2]; prof = sys.argv[3] if len(sys.argv) > 3 else 'profile'
want = Path(f'version-{v}/index.html').read_bytes()
def get(u):
    r = subprocess.run(['curl', '-s', '-m', '20', '-w', '\n%{http_code} %{redirect_url}', u], capture_output=True).stdout; b, _, c = r.rpartition(b'\n'); return b, c.decode().strip()
ok = lambda w, g, m='': print('ok  ' if g else 'FAIL', w, m)
b, c = get(url); ok(f'the page is exactly version {v}', b == want, f'{c}, {len(b)} bytes, uploaded {len(want)}')
if b != want: Path('arrived.html').write_bytes(b); print('  saved as arrived.html')
if url.startswith('https'): print('  http answers:', get(url.replace('https', 'http', 1))[1])
for p in ('agreed.md', 'instructions.md', 'host.json', 'card-game.html', 'plan.json', 'version-3/index.html', 'old-versions/version-2/card-game.html', '.git/config'):
    x, c = get(url + p); ok(f'/{p}', x == want or not c.startswith('200'), c + (' (the game)' if x == want else ''))
with sync_playwright() as p:
    c = p.chromium.launch_persistent_context(prof, headless=True, viewport={'width': 768, 'height': 1024}); c.add_init_script('const t=window.setTimeout; window.setTimeout=(f,ms,...a)=>t(f,0,...a)'); g = c.new_page(); err, asked = [], []
    g.on('pageerror', lambda e: err.append(str(e))); g.on('request', lambda r: asked.append(r.url)); g.goto(url); first = g.locator('#messages').inner_text().split('\n')[0]; last = Path(prof + '-next.txt')
    if last.exists(): ok('who begins is remembered from the last try', first == last.read_text(), first)
    else: print('  first visit:', first)
    ok('version on the page', g.locator('footer').inner_text() == f'Version {v}', g.locator('footer').inner_text())
    seen = set()
    for n in range(6):
        for _ in range(3000):
            if g.locator('#actions button', has_text='Play again').count(): break
            if not g.evaluate("""() => { const b=[...document.querySelectorAll('#actions button,#theirs button,#mine button')].filter(e=>!e.disabled && e.onclick); if(!b.length) return 0; b[Math.floor(Math.random()*b.length)].click(); return 1 }"""): g.wait_for_timeout(5)
        end = g.locator('#messages').inner_text().strip().split('\n')[-1]; nxt = 'A new game. You begin.' if end.startswith('You begin') else 'A new game. The tablet begins.'; g.reload(); now = g.locator('#messages').inner_text().split('\n')[0]; seen.add(nxt); ok(f'game {n + 1} played to the end, next starter kept', now == nxt, end)
        if 'tablet' in nxt and n: break
    last.write_text(now); g.screenshot(path=f'public-v{v}.png'); ok('no errors', not err, err); print('  asked for:', sorted(set(asked))); c.close()
