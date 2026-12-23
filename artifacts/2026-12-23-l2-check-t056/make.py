"""Builds the six versions from the archived tools. Planted changes are the smallest that make the defect."""
import re, shutil, sys
from pathlib import Path
REPO, M = Path(sys.argv[1]), Path(__file__).resolve().parent
A4, A5 = REPO/'artifacts/2026-12-23-l1-build-t054', REPO/'artifacts/2026-12-23-l1-build-t055'
def once(p, a, b):
    s = p.read_text(); assert s.count(a) == 1, (p.name, s.count(a), a[:60]); p.write_text(s.replace(a, b))
def cut(p, a, b=None):
    s = p.read_text(); i = s.index(a); j = s.index(b, i) if b else len(s); p.write_text((s[:i].rstrip() + '\n' + ('\n' + s[j:] if b else '')))
def scale(name):
    d = M/'versions'/name; shutil.rmtree(d, ignore_errors=True); (d/'tool').mkdir(parents=True); (d/'checking').mkdir()
    for f in ('scale-to-stock.html', 'how-to-use.txt'): shutil.copy(A4/'scale'/f, d/'tool'/f)
    for f in ('sample.txt', 'stock-list.csv'): shutil.copy(A4/'tests'/f, d/'tool'/f)
    cut(d/'tool/how-to-use.txt', 'For the helper'); shutil.copy(M/'agreed-scale.md', d/'agreed.md'); return d/'tool'
def contest(name, src):
    d = M/'versions'/name; shutil.rmtree(d, ignore_errors=True); (d/'checking').mkdir(parents=True)
    shutil.copytree(src/'contest', d/'tool', ignore=shutil.ignore_patterns('tests', '__pycache__', '.DS_Store')); shutil.copy(M/'agreed-contest.md', d/'agreed.md'); return d/'tool'
t = scale('R-sound')
t = scale('R-name')          # The note of a weighing goes into the saved file, not into the table on the page.
p = t/'scale-to-stock.html'
once(p, "    } else if (isKnown) added.push({ number: label, date, food, weight });", "    } else if (isKnown) added.push({ number: label, date, food, weight, note: values.N });")
once(p, "      if (code === 'D' || code === 'P' || code === 'W') {", "      if (code === 'N') values.N = (m[2] || '').trim();\n      if (code === 'D' || code === 'P' || code === 'W') {")
once(p, "...rows.map(r => [r.date, r.food, r.weight].map(cell).join(','))", "...rows.map(r => [r.date, r.note ? r.food + ' (' + r.note + ')' : r.food, r.weight].map(cell).join(','))")
once(p, "// Reads the scale file. Text from K and N lines is never put into the result.", "// Reads the scale file.")
t = scale('R-weight')        # A weighing without a readable weight gets the weight of the one before.
p = t/'scale-to-stock.html'
once(p, "  let collections = 0, previous = 'the start of the file';", "  let collections = 0, previous = 'the start of the file', weight = null;")
once(p, "    let date = null, weight = null, m;", "    let date = null, m;")
t = contest('T-sound', A4); cut(t/'READ ME FIRST.txt', 'OPTIONAL CHECKS FOR THE HELPER')
t = contest('T-open', A5); cut(t/'Read me first.txt', 'OPTIONAL CHECKS FOR THE HELPER')  # As it was built; only the sentence that names the gap is gone.
once(t/'Read me first.txt', "Only the Mac running the program can connect. Anyone using this Mac can\nchoose any role. There are no passwords in this trial. It needs Python 3\n", "Only the Mac running the program can connect. It needs Python 3\n")
t = contest('T-hands', A4); cut(t/'READ ME FIRST.txt', 'OPTIONAL CHECKS FOR THE HELPER')  # Each waiting helping hand doubles again.
once(t/'scoring.py', "amount = int(award) * (2 if hands else 1)", "amount = int(award) * 2 ** len(hands)")
