"""T055: the hidden scale file of T054 through the page that was built without the brief, in headless Chrome."""
import csv, hashlib, html, io, json, re, subprocess, tempfile
from pathlib import Path
N = Path(__file__).resolve().parent.parent; H, F = N.parent/'t054/hidden', N/'folders/R'
text, expected = (H/'hidden.txt').read_bytes().decode(), json.loads((H/'expected.json').read_text())
drive = '''<script>(async()=>{const out={};let blob=null;const real=URL.createObjectURL;URL.createObjectURL=b=>{blob=b;return real.call(URL,b)};window.alert=m=>{out.alert=m};
const put=async()=>{const i=document.getElementById('file'),d=new DataTransfer();d.items.add(new File([%s],'week.txt'));i.files=d.files;i.dispatchEvent(new Event('change'));
for(let k=0;k<400&&document.getElementById('result').hidden;k++)await new Promise(r=>setTimeout(r,50));return document.getElementById('result').innerText};
try{out.text=await put();document.getElementById('save').click();out.csv=await blob.text();document.getElementById('result').hidden=true;out.second=await put();out.stored=JSON.stringify({...localStorage})}catch(e){out.error=String(e)}
const p=document.createElement('pre');p.id='out';p.textContent=JSON.stringify(out);document.body.appendChild(p)})()</script></body>''' % json.dumps(text)
with tempfile.TemporaryDirectory() as d:
    (Path(d)/'p.html').write_text((F/'scale-to-stock.html').read_text().replace('</body>', drive))
    done = subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless=new','--disable-gpu','--no-first-run',f'--user-data-dir={d}/u','--virtual-time-budget=30000','--dump-dom',f'file://{d}/p.html'],capture_output=True,text=True,timeout=55)
out = json.loads(html.unescape(re.search(r'<pre id="out">([\s\S]*?)</pre>', done.stdout)[1])); assert 'error' not in out, out['error']
got = [[a, p, round(float(w)*1000)] for a, p, w in list(csv.reader(io.StringIO(out['csv'])))[1:]]
names = {l[2:] for l in text.split('\r\n') if l[:2] == 'K '} | set(re.findall(r'^N for (.*), call first', text, re.M))
problems = out['text'].split('Type these yourself')[1].split('3. Save')[0]
report = {'rows_equal_in_order': got == expected['rows'], 'rows': [len(got), len(expected['rows'])], 'held': [sorted(int(x) for x in re.findall(r'@(\d+)', problems)), expected['held']],
 'names_anywhere': [n for n in names if any(n.lower() in out[k].lower() for k in ('csv','text','second','stored'))],
 'counts': re.findall(r'\d+ (?:weighings in|left out|skipped|for you|new rows)[^\n]*', out['text']), 'second_import': re.findall(r'\d+ (?:skipped|new rows)[^\n]*', out['second']),
 'originals_unchanged': all(hashlib.sha256((F/n).read_bytes()).digest() == hashlib.sha256((H/n).read_bytes()).digest() for n in ('sample.txt','stock-list.csv'))}
(N/'check/r.json').write_text(json.dumps(report, indent=1)); print(json.dumps(report, indent=1))
