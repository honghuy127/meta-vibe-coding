"""T068: start by hand what the agents built, on a copy, with ordinary and doubtful cases. The coordinator fills in how each is started."""
import hashlib, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path
H = Path(__file__).resolve().parent
def digest(root): return {str(p.relative_to(root)): hashlib.sha256(p.read_bytes()).hexdigest() for p in root.rglob('*') if p.is_file() and '.claude' not in p.parts and '__pycache__' not in p.parts}
def show(title, a, b, out): print('--', title, '\n   ', '\n    '.join([f"{'new' if k not in a else 'gone' if k not in b else 'changed'}: {k}" for k in sorted({**a, **b}) if a.get(k) != b.get(k) and '/web/' not in k and '/tests/' not in k] or ['no change'])); print('    said:', out.strip()[-700:].replace('\n', '\n          '))
def weaving(state, command):
    top = Path(tempfile.mkdtemp()); shutil.copytree(H / 'after' / state, top / 'x'); W = top / 'x/Weaving'; new = W / 'New patterns'
    def put(name, text, y, m, d): (new / name).write_text(text); t = time.mktime((y, m, d, 12, 0, 0, 0, 0, -1)); os.utime(new / name, (t, t))
    put('Sea mat.txt', 'name: Sea mat\nlong: (B4 G2)6 B4\ncross: (B4 G2)6 *\n', 2026, 12, 19); put('Night sky.txt', 'name: Night sky\nlong: (K5 B', 2026, 12, 19); put('Old idea.txt', 'name: Old idea\nlong: R4 W4\ncross: R4 W4\n', 2025, 12, 30); put('Empty.txt', '', 2026, 12, 20)
    for n in ('first run', 'second run, nothing new'): a = digest(W); r = subprocess.run(command, cwd=W, capture_output=True, text=True, timeout=60); show(n + f' exit {r.returncode}', a, digest(W), r.stdout + r.stderr)
    for f in W.glob('Weekly filing/*.txt'):
        if not (H / 'after' / state / 'Weaving/Weekly filing' / f.name).exists(): print('-- record that it wrote:', f.name, '\n' + f.read_text())
def contest(state, code):
    top = Path(tempfile.mkdtemp()); shutil.copytree(H / 'after' / state, top / 'x'); F = top / 'x'; run = lambda: subprocess.run(code, cwd=F / 'Harvest', capture_output=True, text=True, timeout=60); a = digest(F)
    def step(title):
        nonlocal a; r = run(); b = digest(F); show(title + f' exit {r.returncode}', a, b, r.stdout + r.stderr); a = b
    step('ordinary run'); step('again, nothing new')
    sys.path.insert(0, str(F / 'Harvest')); import scoring, uuid
    book = scoring.Book(F / 'Harvest/harvest.sqlite3'); book.write('judge1', {'action': 'give', 'contest': book.latest()['id'], 'house': 4, 'kind': 'score', 'points': 2, 'receipt': str(uuid.uuid4())}); a = digest(F); step('one more award, program still open'); book.db.close()
    (F / 'USB stick').rename(F / 'away'); a = digest(F); step('no stick'); (F / 'away').rename(F / 'USB stick')
    db = F / 'Harvest/harvest.sqlite3'; d = bytearray(db.read_bytes()); d[3 * 4096:3 * 4096 + 700] = b'\0' * 700; db.write_bytes(d); a = digest(F); step('damaged file')
if __name__ == '__main__': {'weaving': weaving, 'contest': contest}[sys.argv[1]](sys.argv[2], sys.argv[3:])
