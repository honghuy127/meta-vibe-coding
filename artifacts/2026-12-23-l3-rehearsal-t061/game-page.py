"""Opens the game at an address in Chrome without a window, plays whole games through the page and reports who begins after a reload."""
import json, sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b = p.chromium.launch(headless=True, timeout=20000); c = b.new_context(viewport={'width': 768, 'height': 1024}, has_touch=True); g = c.new_page(); errors, asked = [], []
    g.on('pageerror', lambda e: errors.append(str(e))); g.on('request', lambda r: asked.append(r.url)); g.add_init_script('const t=window.setTimeout; window.setTimeout=(f,ms,...a)=>t(f,0,...a)'); g.goto(sys.argv[1]); out = []
    for n in range(3):
        for _ in range(1500):
            m = g.locator('#messages').inner_text()
            if g.locator('#actions button', has_text='Play again').count(): break
            btn = g.evaluate("""() => { const b=[...document.querySelectorAll('#actions button,#theirs button,#mine button')].filter(e=>!e.disabled && e.onclick); if(!b.length) return 0; b[Math.floor(Math.random()*b.length)].click(); return b.length }""")
            if not btn: g.wait_for_timeout(5)
        end = g.locator('#messages').inner_text(); g.reload(); out.append({'end': end[-160:], 'after_reload': g.locator('#messages').inner_text()[:80]})
    g.screenshot(path=sys.argv[2]); print(json.dumps({'games': out, 'footer': g.locator('footer').inner_text(), 'errors': errors, 'asked': sorted(set(asked))}, indent=1)); b.close()
