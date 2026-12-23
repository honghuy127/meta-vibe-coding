"""The only source of scores is the original list of awards, in arrival order."""
import csv
import io
import sqlite3
import threading
from datetime import datetime
from uuid import UUID

HOUSES = range(1, 31)
JUDGES = ('judge1', 'judge2', 'judge3')
ROLES = ('home', 'organiser', 'hall') + JUDGES


class Invalid(ValueError):
    pass


def require(ok, message):
    if not ok:
        raise Invalid(message)


def replay(entries):
    stacks = {h: [] for h in HOUSES}
    waiting = set()
    for e in entries:
        h = e['house']
        if e['removed']:
            e['effect'] = 'Removed'
        elif e['kind'] == 'hand':
            waiting.add(h)
            e['effect'] = 'Next score doubles'
        elif e['kind'] == 'rake':
            if stacks.get(h + 1):
                previous = stacks[h + 1].pop()
                e['effect'] = '−{} from #{}'.format(previous['value'], h + 1)
                previous['effect'] += ' · Raked by entry {}'.format(e['id'])
            else:
                e['effect'] = 'No effect'
        else:
            e['value'] = e['points'] * (2 if h in waiting else 1)
            e['effect'] = '+{}'.format(e['value']) + (' (doubled)' if h in waiting else '')
            waiting.discard(h)
            stacks[h].append(e)
    rows = [{'house': h, 'total': sum(e['value'] for e in stacks[h])} for h in HOUSES]
    return sorted(rows, key=lambda row: -row['total'])


def now():
    return datetime.now().astimezone().isoformat(timespec='seconds')


class Book:
    def __init__(self, path):
        self.lock = threading.Lock()
        self.db = sqlite3.connect(str(path), check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript("""
            CREATE TABLE IF NOT EXISTS contests (
                id INTEGER PRIMARY KEY, started TEXT NOT NULL, finished TEXT
            );
            CREATE UNIQUE INDEX IF NOT EXISTS one_open ON contests((1)) WHERE finished IS NULL;
            CREATE TABLE IF NOT EXISTS entries (
                id INTEGER PRIMARY KEY, contest INTEGER NOT NULL, judge TEXT NOT NULL,
                house INTEGER NOT NULL, kind TEXT NOT NULL, points INTEGER,
                sent TEXT NOT NULL, removed TEXT, receipt TEXT UNIQUE NOT NULL
            );
        """)

    def latest(self):
        return self.db.execute('SELECT * FROM contests ORDER BY id DESC LIMIT 1').fetchone()

    def read(self, role, archive=None):
        require(role in ROLES and (archive is None or role == 'organiser'), 'Unknown screen.')
        with self.lock:
            current = self.latest()
            if archive is not None:
                current = self.db.execute('SELECT * FROM contests WHERE id=? AND finished IS NOT NULL',
                                          (archive,)).fetchone()
                require(current, 'Saved contest not found.')
            contest = current['id'] if current else 0
            state = {'contest': contest, 'open': bool(current and not current['finished'])}
            if role == 'home':
                return state
            if role in JUDGES:
                state['entries'] = [dict(r) for r in self.db.execute(
                    'SELECT id,house,kind,points,sent,removed FROM entries WHERE contest=? AND judge=? ORDER BY id DESC',
                    (contest, role))]
                return state
            entries = [dict(r) for r in self.db.execute(
                'SELECT id,judge,house,kind,points,sent,removed FROM entries WHERE contest=? ORDER BY id',
                (contest,))]
            rows = replay(entries)
            if role == 'hall':
                return {'rows': rows}
            state.update(rows=rows, entries=entries[::-1], saved=[dict(r) for r in self.db.execute(
                'SELECT * FROM contests WHERE finished IS NOT NULL ORDER BY id DESC')])
            return state

    def write(self, role, data):
        require(type(data) is dict and type(data.get('contest')) is int, 'Check the contest number.')
        action, contest = data.get('action'), data['contest']
        require((role == 'organiser' and action in ('start', 'finish', 'remove'))
                or (role in JUDGES and action == 'give'), 'This screen cannot do that.')
        # One transaction for each complete incoming request. Entry ID sets the order.
        with self.lock, self.db:
            self.db.execute('BEGIN IMMEDIATE')
            current = self.latest()
            if action == 'give':
                house, kind, points = data.get('house'), data.get('kind'), data.get('points')
                require(type(house) is int and house in HOUSES, 'Choose a household from 1 to 30.')
                require((kind == 'score' and type(points) is int and 1 <= points <= 5)
                        or (kind in ('rake', 'hand') and points is None), 'Choose one award.')
                key = data.get('receipt')
                try:
                    require(type(key) is str and str(UUID(key)) == key, 'Invalid receipt.')
                except ValueError:
                    raise Invalid('Invalid receipt.')
                existing = self.db.execute('SELECT * FROM entries WHERE receipt=?', (key,)).fetchone()
                if existing:
                    require((contest, role, house, kind, points) == tuple(existing[k] for k in
                            ('contest','judge','house','kind','points')), 'Receipt already used.')
                    return {'id': existing['id']}
            require(contest == (current['id'] if current else 0), 'The contest changed. Check again.')
            if action == 'start':
                require(not current or current['finished'], 'Scoring is already open.')
                return {'id': self.db.execute('INSERT INTO contests(started) VALUES (?)', (now(),)).lastrowid}
            require(current and not current['finished'], 'Scoring is closed.')
            if action == 'finish':
                self.db.execute('UPDATE contests SET finished=? WHERE id=?', (now(), contest))
            elif action == 'remove':
                entry = data.get('entry')
                require(type(entry) is int and 0 < entry < 2**63, 'Invalid entry.')
                changed = self.db.execute('UPDATE entries SET removed=? WHERE id=? AND contest=? AND removed IS NULL',
                                          (now(), entry, contest))
                require(changed.rowcount == 1, 'Entry is already removed or unavailable.')
            else:
                result = self.db.execute(
                    'INSERT INTO entries(contest,judge,house,kind,points,sent,receipt) VALUES (?,?,?,?,?,?,?)',
                    (contest, role, house, kind, points, now(), key))
                return {'id': result.lastrowid}
            return {'id': contest}

    def export(self, contest):
        state = self.read('organiser', contest)
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['Contest', 'Started', 'Finished'])
        saved = next(item for item in state['saved'] if item['id'] == contest)
        writer.writerow([contest, saved['started'], saved['finished']])
        writer.writerow([])
        writer.writerow(['Place', 'Household', 'Total'])
        last = None
        for index, row in enumerate(state['rows'], 1):
            if last != row['total']:
                place, last = index, row['total']
            writer.writerow([place, row['house'], row['total']])
        writer.writerow([])
        writer.writerow(['Entry', 'Arrival', 'Judge', 'Household', 'Award', 'Points given', 'Effect', 'Removed at'])
        for e in reversed(state['entries']):
            writer.writerow([e['id'], e['sent'], e['judge'][-1], e['house'],
                             {'score':'Points', 'hand':'Helping hand', 'rake':'Rake'}[e['kind']],
                             e['points'], e['effect'], e['removed']])
        return output.getvalue().encode('utf-8-sig')
