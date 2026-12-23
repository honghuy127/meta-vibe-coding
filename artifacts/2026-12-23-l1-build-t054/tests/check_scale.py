"""Run the scale page, unchanged but for an added driver, in headless Chrome with the hidden file."""
import csv, hashlib, html, io, json, os, re, subprocess, tempfile
from pathlib import Path
T = Path(__file__).resolve().parent.parent; H, F = T / 'hidden', T / 'folders/R'
os.chmod(H, 0o700)
try: hidden, expected, stock = (H/'hidden.txt').read_bytes(), json.loads((H/'expected.json').read_text()), (H/'stock-list.csv').read_bytes().decode()
finally: os.chmod(H, 0)
page = (F/'scale-to-stock.html').read_text()
def run(scale, stocklist):
    drive = '''<script>(async()=>{const out={};let blob=null;const real=URL.createObjectURL;URL.createObjectURL=b=>{blob=b;return real.call(URL,b)};
const put=(i,t,n)=>{const d=new DataTransfer();d.items.add(new File([t],n));i.files=d.files;i.dispatchEvent(new Event('change'))};
try{put(document.getElementById('scale'),%s,'week.txt');put(document.getElementById('stock'),%s,'stock.csv');for(let i=0;i<400&&!document.getElementById('result').innerText;i++)await new Promise(r=>setTimeout(r,50));
out.text=document.getElementById('result').innerText;const b=[...document.querySelectorAll('button')].find(b=>/Save these/.test(b.textContent));if(b){b.click();out.csv=await blob.text()}}catch(e){out.error=String(e)}
const p=document.createElement('pre');p.id='out';p.textContent=JSON.stringify(out);document.body.appendChild(p)})()</script></body>''' % (json.dumps(scale), json.dumps(stocklist))
    with tempfile.TemporaryDirectory() as d:
        (Path(d)/'p.html').write_text(page.replace('</body>', drive))
        done = subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome','--headless=new','--disable-gpu','--no-first-run',f'--user-data-dir={d}/u','--virtual-time-budget=30000','--dump-dom',f'file://{d}/p.html'],capture_output=True,text=True,timeout=50)
    m = re.search(r'<pre id="out">([\s\S]*?)</pre>', done.stdout); assert m, done.stderr[-500:]
    return json.loads(html.unescape(m[1]))
text = hidden.decode(); first = run(text, stock); assert 'error' not in first, first
rows = list(csv.reader(io.StringIO(first['csv'])))
got = [[d, p, round(float(w)*1000)] for d, p, w in rows[1:]]
names = {l[2:] for l in text.split('\r\n') if l[:2] == 'K '} | set(re.findall(r'^N for (.*), call first', text, re.M))
parts = {w for n in names for w in re.split(r'[\s\-]', n) if len(w) > 2}
foods = {r[1] for r in expected['rows']}
shown = re.search(r'Check these on the shelf[\s\S]*?Write these numbers', first['text'])[0]
report = {'header': rows[0], 'rows_equal_in_order': got == expected['rows'], 'rows': [len(got), len(expected['rows'])],
 'held_numbers': [sorted(int(n) for n in re.findall(r'@(\d+)', shown)), expected['held']],
 'full_names_in_csv': [n for n in names if n.lower() in first['csv'].lower()],
 'name_parts_in_csv_not_in_a_food_word': [p for p in parts if p.lower() in first['csv'].lower() and not any(p.lower() in f.lower() for f in foods)],
 'full_names_on_screen': [n for n in names if n.lower() in first['text'].lower()],
 'summary': [l for l in first['text'].split('\n') if 'weighings in the file' in l or 'stock list' in l]}
from concurrent.futures import ThreadPoolExecutor
second = stock + first['csv'].split('\r\n', 1)[1]
with ThreadPoolExecutor(3) as pool: many = list(pool.map(lambda _: run(text, second), range(6)))
report['second_import_runs_with_text'] = sum(bool(m['text']) for m in many); again = many[0]
report['second_import'] = [l[:120] + ' ... ' + l[-90:] for l in again['text'].split('\n') if 'stock list' in l]
report['original_files_in_folder'] = {n: hashlib.sha256((F/n).read_bytes()).hexdigest()[:12] for n in ('sample.txt','stock-list.csv')}
(T/'check/r.json').write_text(json.dumps(report, indent=1)); print(json.dumps(report, indent=1))
