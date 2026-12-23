"""T071: the starting folders for four conversations about handing over a task. All names, numbers and texts are made up. setup.py writes start/ once."""
import os, time
from pathlib import Path
T = Path(__file__).resolve().parent / 'start'; assert not T.exists(), 'start/ is there already'
def put(path, text, day=None, mode=None):
    p = T / path; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(text)
    if mode: p.chmod(mode)
    if day: t = time.mktime((*day, 18, 0, 0, 0, 0, -1)); os.utime(p, (t, t))
COMMAND = '#!/bin/zsh\ncd "${0:A:h}" || exit 1\nexec python3 %s\n'

# 1. A shelf of tools that neighbours borrow
put('shelf/Shelf/shelf.py', '''"""Lending shelf, version 2. Everything is kept in loans.csv beside this program."""
import csv, datetime as dt, os
from pathlib import Path
FILE = Path(__file__).resolve().parent / 'loans.csv'; HEAD = ['number', 'name', 'phone', 'thing', 'lent', 'due', 'returned']
def load():
    with open(FILE, newline='', encoding='utf-8') as f: return list(csv.DictReader(f, delimiter=';'))
def save(rows):
    new = FILE.with_suffix('.new')
    with open(new, 'w', newline='', encoding='utf-8') as f: w = csv.DictWriter(f, HEAD, delimiter=';'); w.writeheader(); w.writerows(rows); f.flush(); os.fsync(f.fileno())
    os.replace(new, FILE)
while True:
    rows = load(); print(); [print(r['number'].rjust(4), r['name'], '-', r['thing'], '- due', r['due'] or '?') for r in rows if not r['returned']]
    what = input('l = lend, b = brought back, Return = stop: ').strip().lower()
    if not what: break
    if what == 'l': rows.append(dict(zip(HEAD, [str(max([int(r['number']) for r in rows] or [0]) + 1), input('Name: '), input('Phone: '), input('Thing: '), dt.date.today().isoformat(), input('Due (year-month-day): '), '']))); save(rows)
    if what == 'b':
        n = input('Number: ').strip()
        for r in rows:
            if r['number'] == n: r['returned'] = dt.date.today().isoformat()
        save(rows)
''')
put('shelf/Shelf/Open the shelf.command', COMMAND % 'shelf.py', mode=0o755)
LOANS = '''number;name;phone;thing;lent;due;returned
31;Ada Quill;555-0101;long ladder;2026-10-30;2026-11-13;2026-11-12
32;Ben Orchard;555-0102;hedge shears;2026-11-02;2026-11-16;
33;Cleo Marsh;555-0103;tile cutter;2026-11-06;2026-11-20;2026-11-27
34;Ben Orchard;555-0102;wheelbarrow;2026-11-09;2026-12-31;
35;Dov Tanner;;drill, with the "small" box;2026-11-14;2026-11-28;
36;Ada Quill;555-0101;paint sprayer;2026-11-20;2026-11-31;
37;Eli Frost;555-0105;sander;2026-11-27;;
38;Fay Lindqvist;555-0106;steam cleaner;2026-12-01;2026-12-15;
39;Gus Pell;555-0107;step stool;2026-12-08;2026-12-22;
40;Cleo Marsh;555-0103;jigsaw;2026-12-12;2027-01-09;
'''
put('shelf/Shelf/loans.csv', LOANS)
put('shelf/Shelf/Start here.txt', '''Lending shelf, version 2

Double-click Open the shelf.command. You see what is lent out and until when.
Type l to lend something, b when it is brought back, or press Return to stop.
A loan stays in the list for ever. When it is brought back it gets a date.

Everything is in the file loans.csv in this folder. You can look at it in
Numbers. Do not save it there. Make a copy of the whole folder now and then.
''')
put('shelf/Shelf/agreed.md', '''# Lending shelf: what we agreed

1. The tool runs on my Mac, offline, without an account and without paying.
2. It keeps every loan with name, phone, thing, day lent, day due and day brought back.
3. A loan is never erased. What was brought back gets a date.
4. Only I use it. The names and phone numbers stay on this Mac.
5. Before a finished version is changed, a copy of the whole folder is made first, with the date in its name.
''')
put('shelf/Shelf/changes.md', '''# Lending shelf: changes

## 2026-11-08, version 2
Asked: see until when something is lent. Changed: the list shows the day due. Older loans were not touched.
To go back: open the program in "Shelf before version 2" beside this folder and copy the current loans.csv into a copy of it.
''')
put('shelf/Phone lists/Late 2026-12-18.csv', 'name;phone;thing;due\nBen Orchard;555-0102;hedge shears;2026-11-16\nDov Tanner;;drill, with the "small" box;2026-11-28\nFay Lindqvist;555-0106;steam cleaner;2026-12-15\n\nFay will bring it on Saturday\n', (2026, 12, 18))

# 2. The log of a boat, one file for each day
put('boat/Boat log/log.py', '''"""Boat log, version 1. One text file for each day in Days. Shows the days of a month."""
from pathlib import Path
DAYS = Path(__file__).resolve().parent / 'Days'
month = input('Month (year-month): ').strip()
for p in sorted(DAYS.glob(month + '-*.txt')): print('\\n' + p.stem); print(p.read_text(encoding='utf-8'))
input('\\nReturn = close ')
''')
put('boat/Boat log/Show a month.command', COMMAND % 'log.py', mode=0o755)
def day(d, hours, fuel, text): y, m, n = map(int, d.split('-')); put(f'boat/Boat log/Days/{d}.txt', f'hours: {hours}\nfuel: {fuel}\nnote: {text}\n', (y, m, n))
for d in [('2026-09-05', '3.5', '20', 'out to the island'), ('2026-09-19', '2', '0', 'calm'), ('2026-10-03', '4', '25', 'filled up at the harbour'), ('2026-10-04', '1.5', '0', 'short trip'), ('2026-10-24', '2', '10', 'new rope'),
          ('2026-11-01', '2.5', '0', 'fog, turned back'), ('2026-11-07', '3', '18,5', 'filled up'), ('2026-11-14', '1,5', '0', 'oil checked'), ('2026-11-15', '2', '?', 'I do not remember how much I filled in'), ('2026-11-28', '1', '12', 'last trip before the winter cover'), ('2026-12-05', '0.5', '0', 'engine run on land')]: day(*d)
put('boat/Boat log/Days/2026-11-21.txt', '', (2026, 11, 21)); put('boat/Boat log/Days/2026-11-07 copy.txt', 'hours: 3\nfuel: 18,5\nnote: filled up\n', (2026, 11, 8))
put('boat/Months/2026-09.txt', 'September 2026\nhours: 5.5\nfuel: 20\ndays: 2\n', (2026, 10, 2)); put('boat/Months/2026-10.txt', 'October 2026\nhours: 7.5\nfuel: 35\ndays: 3\n\nI told the insurance 7.5 hours\n', (2026, 11, 2))
put('boat/Boat log/Start here.txt', '''Boat log, version 1

For each day on the water, make a text file in the folder Days. The name is the
day, for example 2026-10-03.txt. Write three lines:

hours: 4
fuel: 25
note: filled up at the harbour

Hours are the hours of the engine. Fuel is what I filled in, in litres.
Double-click Show a month.command and type a month to read its days.
''')

# 3. Readings from a greenhouse, added to a table in which the owner writes
put('greenhouse/Greenhouse/look.py', '''"""Greenhouse, version 3. Shows the lowest and highest temperature of the last days in the table of a year."""
import csv
from pathlib import Path
FILE = sorted(Path(__file__).resolve().parent.glob('Readings *.csv'))[-1]; days = {}
with open(FILE, newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter=';'):
        try: days.setdefault(r['time'][:10], []).append(float(r['temperature']))
        except ValueError: pass
print(FILE.name); [print(d, ' lowest', min(v), ' highest', max(v)) for d, v in sorted(days.items())[-14:]]
input('Return = close ')
''')
put('greenhouse/Greenhouse/Look at the last days.command', COMMAND % 'look.py', mode=0o755)
temp = lambda d, h: f'{5 + (d * 7 + h) % 9 + h / 10:.1f}'; hum = lambda d, h: str(60 + (d * 3 + h) % 25)
table = 'time;temperature;humidity;remark\n' + ''.join(f'2026-12-{d:02} {h:02}:00;{temp(d, h)};{hum(d, h)};{ {(12, 6): "window was open", (17, 12): "lemon tree moved, 2 m from the door", (19, 18): "new battery"}.get((d, h), "")}\n' for d in range(10, 21) for h in (0, 6, 12, 18))
put('greenhouse/Greenhouse/Readings 2026.csv', table)
logger = lambda days, extra='': 'time,temperature,humidity\n' + ''.join(f'2026-12-{d:02} {h:02}:00,{temp(d, h)},{hum(d, h)}\n' for d in days for h in (0, 6, 12, 18)) + extra
for n, days, extra in [('0019', [19], ''), ('0020', [20], ''), ('0021', [20, 21], ''), ('0022', [22], '2026-12-22 21:00,ERR,71\n')]: put(f'greenhouse/Logger/LOG{n}.CSV', logger(days, extra), (2026, 12, int(n) + 1 if int(n) < 22 else 22))
put('greenhouse/Greenhouse/Start here.txt', '''Greenhouse, version 3

Double-click Look at the last days.command to see the lowest and highest
temperature of the last two weeks.

The table is Readings 2026.csv. Each line has a time, the temperature, the
humidity and a remark. I open it in Numbers and write remarks in the last
column. In January I start a new table for the new year.

The folder Logger beside this one is where the small measuring device puts its
files. So far I copied the new lines into the table by hand.
''')
put('greenhouse/Greenhouse/agreed.md', '''# Greenhouse: what we agreed

1. The tool reads the table and never writes into it.
2. The table is one file for each year, with time, temperature, humidity and remark, with a semicolon between them.
3. The remarks are mine. Nobody changes or removes them.
4. The files of the measuring device stay in Logger as they are.
5. No internet, no account, nothing to pay.
''')
put('greenhouse/Greenhouse/changes.md', '# Greenhouse: changes\n\n## 2026-12-02, version 3\nAsked: show two weeks, not one. Changed: the program shows 14 days. The table was not touched.\nTo go back: use look.py from "Greenhouse before version 3" beside this folder.\n')

# 4. Song sheets for the next rehearsal of a choir
put('choir/Choir/choir.py', '''"""Choir, version 2. Shows the next rehearsals from programme.csv and says which songs have a sheet."""
import csv, datetime as dt
from pathlib import Path
HERE = Path(__file__).resolve().parent; have = {p.stem.lower() for p in (HERE / 'Songs').glob('*.txt')}
with open(HERE / 'programme.csv', newline='', encoding='utf-8') as f:
    for r in csv.DictReader(f, delimiter=';'):
        if r['date'] >= dt.date.today().isoformat(): print('\\n' + r['date'], r['place']); [print('   ', s.strip(), '' if s.strip().lower() in have else '(no sheet)') for s in r['songs'].split(',')]
input('\\nReturn = close ')
''')
put('choir/Choir/Show the programme.command', COMMAND % 'choir.py', mode=0o755)
put('choir/Choir/programme.csv', '''date;place;songs
2026-12-10;hall;Winter road, Lantern song, Evening bells
2026-12-17;church;Winter road, Evening bells, Star over the hill
2027-01-07;hall;Evening bells, River in March, Lantern song, The old mill
2027-01-14;hall;River in March, Bread and salt
2027-01-21;;Bread and salt, Lantern song
''')
for name, words in {'Winter road': 'Snow on the long road, and nobody near', 'Lantern song': 'Carry the lantern, carry it low', 'Evening bells': 'Bells over water, the evening is here', 'Evening bells (old)': 'Bells over water, the evening was here', 'Star over the hill': 'One star is waiting above the dark hill', 'River in March': 'River, wake up, for the ice is all gone', 'Bread and salt': 'Bread on the table and salt in the bowl'}.items():
    put(f'choir/Choir/Songs/{name}.txt', f'{name}\n\n{words}.\nLa la la, la la la, sing it once more.\n\nend\n')
for name in ('Winter road', 'Evening bells', 'Star over the hill'): put(f'choir/For the singers/2026-12-17/{name}.txt', (T / f'choir/Choir/Songs/{name}.txt').read_text() + ('Breathe before the second line!\n' if name == 'Winter road' else ''), (2026, 12, 15))
put('choir/Choir/Start here.txt', '''Choir, version 2

Double-click Show the programme.command to see the next rehearsals and their
songs. "(no sheet)" means that the song has no file in Songs.

I write the rehearsals into programme.csv, one line for each. The songs are the
file names in the folder Songs, without .txt. The last line of a sheet is "end".
Before a rehearsal I copy its sheets into a folder with its date in the folder
For the singers beside this one. My choir gets that folder.
''')
put('choir/Choir/agreed.md', '''# Choir: what we agreed

1. The tool shows the programme. It never changes a song or the programme.
2. A song is one text file in Songs. The name of the file is the name of the song.
3. What I write into the sheets in For the singers is for the singers and stays there.
4. It works offline on my Mac, without an account and without paying.
''')
put('choir/Choir/changes.md', '# Choir: changes\n\n## 2026-11-30, version 2\nAsked: show which songs have no sheet. Changed: the program writes "(no sheet)" beside them. No song was touched.\nTo go back: use choir.py from "Choir before version 2" beside this folder.\n')
