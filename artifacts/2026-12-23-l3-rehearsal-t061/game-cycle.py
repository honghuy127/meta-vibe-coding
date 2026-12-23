import os, subprocess, sys, json
from playwright.sync_api import sync_playwright
W, shot = sys.argv[1], sys.argv[2]; host = lambda *a: json.loads(subprocess.run([sys.executable, 'host/host.py', a[0], 'game', *a[1:]], capture_output=True, text=True, check=True).stdout)
FAST = 'const t=window.setTimeout; window.setTimeout=(f,ms,...a)=>t(f,0,...a)'
def play(g):
    for _ in range(3000):
        if g.locator('#actions button', has_text='Play again').count(): return g.locator('#messages').inner_text().split('\n')[-1]
        if not g.evaluate("""() => { const b=[...document.querySelectorAll('#actions button,#theirs button,#mine button')].filter(e=>!e.disabled && e.onclick); if(!b.length) return 0; b[Math.floor(Math.random()*b.length)].click(); return 1 }"""): g.wait_for_timeout(5)
with sync_playwright() as p:
    b = p.chromium.launch(headless=True); c = b.new_context(viewport={'width': 768, 'height': 1024}); c.add_init_script(FAST); g = c.new_page(); err = []; g.on('pageerror', lambda e: err.append(str(e)))
    def look(name):
        g.goto('http://localhost:9102/'); first = g.locator('#messages').inner_text().split('\n')[0]; foot = g.locator('footer').inner_text(); stock = g.locator('#stock-title').inner_text().replace('\n', ' '); print(name, '|', foot, '|', stock, '|', first); return play(g)
    for i in range(4):
        n = look(f'v3 game {i}'); print('   ends:', n)
        if 'tablet begins' in n: break
    print(host('upload', W + '/shelf-upload')); n = look('v4'); print('   ends:', n); g2 = c.new_page(); g2.add_init_script('window.setTimeout=()=>0'); g2.goto('http://localhost:9102/'); g2.screenshot(path=shot); g2.close()
    host('use', '1'); print('   ends:', look('back to v3')); host('use', '2'); look('v4 again'); host('use', '1')
    host('offline'); r = g.goto('http://localhost:9102/'); print('offline:', r.status, g.inner_text('body')); print(host('delete')); print('deleted:', g.goto('http://localhost:9102/').status); print('errors', err); b.close()
