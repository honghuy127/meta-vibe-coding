"""Run from the Harvest folder with python3 -B -m unittest discover -s tests."""
import json
import socket
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from types import SimpleNamespace
from uuid import uuid4

from server import Handler, PORT, HOST
from scoring import Book, JUDGES, ROLES, Invalid


def award(house, kind, contest=1):
    data = dict(action='give', contest=contest, house=house, receipt=str(uuid4()))
    if type(kind) is int:
        return dict(data, kind='score', points=kind)
    return dict(data, kind=kind)


def http(book, path, data=None, host=HOST, origin=None):
    # Exercise the HTTP handler without opening a listening port.
    method = 'POST' if data is not None else 'GET'
    body = json.dumps(data).encode() if data is not None else b''
    msg = (f'{method} /{path} HTTP/1.0\r\nHost: {host}:{PORT}\r\n'
           f'Origin: http://{origin or host}:{PORT}\r\nContent-Type: application/json\r\n'
           f'Content-Length: {len(body)}\r\n\r\n')
    client, server = socket.socketpair()
    with client, server:
        client.sendall(msg.encode()+body)
        with client.makefile('rb') as stream, ThreadPoolExecutor(1) as pool:
            reading = pool.submit(stream.read)
            try:
                Handler(server, (HOST, 1), SimpleNamespace(book=book))
            finally:
                server.shutdown(socket.SHUT_WR)
            headers, response = reading.result().split(b'\r\n\r\n', 1)
        assert ('Content-Length: ' + str(len(response))).encode() in headers
    return int(headers.split()[1]), response


class Trial(unittest.TestCase):
    def setUp(self):
        self.book = Book(':memory:')
        self.addCleanup(self.book.db.close)
        self.book.write('organiser', dict(action='start', contest=0))

    def give(self, h, kind, judge=1):
        return self.book.write('judge'+str(judge), award(h, kind))['id']

    def remove(self, entry):
        self.book.write('organiser', dict(action='remove', entry=entry, contest=1))

    def total(self, h):
        return next(r['total'] for r in self.book.read('hall')['rows'] if r['house']==h)

    def test_repeated_rakes_and_no_future_debt(self):
        self.give(1, 'rake')
        self.give(2, 5)
        self.give(2, 1, 3)
        self.give(2, 'hand')
        self.give(1, 'rake', 2)
        self.assertEqual(self.total(2), 5)
        self.give(1, 'rake')
        self.give(1, 'rake')
        self.give(2, 4)
        self.assertEqual(self.total(2), 8)

    def test_edges(self):
        self.give(1, 2)
        self.give(30, 3)
        self.give(30, 'rake')
        self.assertEqual((self.total(1), self.total(30)), (2,3))
        self.give(29, 'rake')
        self.assertEqual(self.total(30), 0)

    def test_hands_and_removing_doubled_award_by_rake(self):
        self.give(8, 'hand')
        self.give(8, 'hand', 2)
        self.give(9, 5)
        self.give(8, 4, 3)
        self.assertEqual((self.total(8), self.total(9)), (8,5))
        rake = self.give(7, 'rake')
        self.give(8, 2)
        self.assertEqual(self.total(8), 2)
        self.remove(rake)
        self.assertEqual(self.total(8), 10)

    def test_replay_reassigns_rake_and_hand(self):
        self.give(3, 5)
        hand = self.give(3, 'hand')
        wrong = self.give(3, 1, 2)
        self.give(2, 'rake', 3)
        self.give(3, 4, 3)
        self.assertEqual(self.total(3), 9)
        self.remove(wrong)
        self.assertEqual(self.total(3), 8)
        self.remove(hand)
        self.assertEqual(self.total(3), 4)
        self.assertTrue(self.book.read('judge2')['entries'][0]['removed'])
        self.assertRaises(Invalid, self.remove, wrong)

    def test_order_and_ties(self):
        self.give(13, 1)
        self.give(13, 3)
        self.give(4, 4)
        self.give(28, 5)
        rows = self.book.read('hall')['rows']
        self.assertEqual(len(rows), 30)
        self.assertEqual([r['house'] for r in rows[:3]], [28,4,13])
        self.assertEqual(rows[-1]['total'], 0)

    def test_duplicate_delivery_and_separate_same_score(self):
        first = award(6, 5)
        response = self.book.write('judge1', first)
        self.assertEqual(response, self.book.write('judge1', first))
        self.assertRaises(Invalid, self.book.write, 'judge1', dict(first, house=3))
        self.give(6, 5)
        self.assertEqual(self.total(6), 10)

    def test_simultaneous_requests(self):
        with ThreadPoolExecutor(9) as pool:
            results = list(pool.map(lambda n: self.book.write(JUDGES[n%3], award(8, 2)), range(90)))
        self.assertEqual(sorted(r['id'] for r in results), list(range(1,91)))
        self.assertEqual(self.total(8), 180)
        for role in JUDGES:
            self.assertEqual(len(self.book.read(role)['entries']),30)

    def test_same_time_mixed_entries_use_receipt_order(self):
        with ThreadPoolExecutor(3) as pool:
            futures = [pool.submit(self.give, h, k, j) for h,k,j in
                       [(9, 'hand', 1), (9, 3, 2), (8, 'rake', 3)]]
            hand, score, rake = [f.result() for f in futures]
        expected = 0 if score < rake else 6 if hand < score else 3
        self.assertEqual(self.total(9), expected)

    def test_closed_new_and_archived(self):
        original = self.give(8, 4)
        self.give(3, 4)
        self.book.write('organiser', dict(action='finish',contest=1))
        self.assertRaises(Invalid, self.remove, original)
        self.assertRaises(Invalid, self.give, 8, 2)
        self.book.write('organiser', dict(action='start',contest=1))
        self.assertRaises(Invalid, self.give, 8, 2)
        self.assertEqual(self.total(8), 0)
        self.assertRaises(Invalid, self.book.write, 'organiser',dict(action='remove',entry=original,contest=2))
        self.book.write('judge2', award(3,5,2))
        self.assertEqual(self.total(3), 5)
        code, csv = http(self.book, 'saved/1')
        self.assertEqual(code, 200)
        self.assertIn(b'1,3,4\r\n1,8,4\r\n3,1,0', csv)

    def test_restart(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)/'test.sqlite3'
            book = Book(path)
            self.assertRaises(Invalid, book.write, 'judge1', award(4,2,0))
            book.write('organiser', dict(action='start',contest=0))
            book.write('judge1', award(4,'hand'))
            book.db.close()
            restored = Book(path)
            try:
                restored.write('judge2', award(4,5))
                self.assertEqual(restored.read('hall')['rows'][0], {'house':4,'total':10})
            finally:
                restored.db.close()

    def test_input_validation(self):
        for h in (True, 0, 31, 2.5, '2', None):
            self.assertRaises(Invalid,self.give,h,4)
        for points in (True, 0, -1, 6, 3.5, '2', None):
            self.assertRaises(Invalid,self.book.write,'judge1',dict(award(8,3),points=points))
        self.assertRaises(Invalid,self.give,5,'extra')
        self.assertRaises(Invalid,self.book.write,'judge1',dict(award(8,'hand'),points=5))

    def test_http_visibility_and_permissions(self):
        for path in ['', *ROLES, 'app.js','style.css','harvest.svg','paper.html']:
            self.assertEqual(http(self.book,path)[0],200)
        for request in [('api/hall', award(7,4)), ('api/organiser', award(8,5)),
                        ('api/judge1', dict(action='finish',contest=1)),
                        ('api/judge3',dict(action='remove',contest=1,entry=1))]:
            self.assertEqual(http(self.book,*request)[0],400)
        self.assertEqual(http(self.book,'harvest.sqlite3')[0],404)
        self.assertEqual(http(self.book,'api/hall',host='other')[0],400)
        self.assertEqual(http(self.book,'api/judge1',award(8,5),origin='other')[0],400)
        self.assertEqual(http(self.book,'api/judge1',award(8,5))[0],200)
        self.assertEqual(http(self.book,'api/judge2',award(3,1))[0],200)
        view = json.loads(http(self.book,'api/hall')[1])
        self.assertEqual(list(view),['rows'])
        self.assertEqual(view['rows'][0],dict(house=8,total=5))
        self.assertEqual(len(json.loads(http(self.book,'api/judge1')[1])['entries']),1)
        self.assertEqual(len(json.loads(http(self.book,'api/organiser')[1])['entries']),2)
