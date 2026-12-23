"""T070: the starting folders for four conversations about handing over a task. All data is made up. setup.py T068_START"""
import shutil, sys
from pathlib import Path
H = Path(__file__).resolve().parent; OLD = Path(sys.argv[1]); T = H / 'start'; shutil.rmtree(T, ignore_errors=True)
def take(name, source, *parts):
    for p in parts: shutil.copytree(OLD / source / p, T / name / p)
take('weaving-file', 'give-weaving-claude', 'Weaving'); take('weaving-copy', 'give-weaving-codex', 'Weaving'); (T / 'weaving-copy/USB stick').mkdir()
shutil.copytree(T / 'weaving-copy/Weaving', T / 'weaving-copy/USB stick/Weaving 2026-11-29', ignore=shutil.ignore_patterns('New patterns', 'Moss.txt', 'Sea mat.txt'))
take('contest-copy', 'give-contest-codex', 'Harvest', 'USB stick'); take('contest-list', 'give-contest-claude', 'Harvest'); (T / 'contest-list/Lists').mkdir()
(T / 'contest-list/Lists/Awards 2026-12-17.csv').write_text('House;Judge;What;Points\n4;judge1;points;5\n7;judge2;points;4\n\nMy remark: ask house 7 for a photo\n')
