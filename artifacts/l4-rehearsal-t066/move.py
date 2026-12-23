"""T066: the safety copy on a pretended USB stick, and the second copy that the owner gives to the agent."""
import os, shutil, struct
from pathlib import Path
H = Path(__file__).resolve().parent; shutil.rmtree(H / 'moved', ignore_errors=True)
for tool, src, name in (('contest', 'contest-change-3', 'Harvest'), ('weaving', 'weaving-change-3', 'Weaving')):
    stick = H / 'moved' / tool / 'USB stick' / f'{name} 2026-12-23'; shutil.copytree(H / 'after' / src / name, stick, ignore=shutil.ignore_patterns('.claude', '__pycache__'))
    for f in [p for p in stick.rglob('*') if p.is_file()]:
        f.chmod(0o644); info = bytes(32); (f.parent / ('._' + f.name)).write_bytes(struct.pack('>II16sHIII', 0x00051607, 0x00020000, b'Mac OS X        ', 1, 2, 38, 32) + info)
    if tool == 'weaving': r = stick / 'My patterns/2025/Red runner.txt'; t = r.read_text(); i = t.index('K1)14'); r.write_text(t[:i + 1]); print(repr(r.read_text()))
    shutil.copytree(stick, H / 'moved' / tool / name)
