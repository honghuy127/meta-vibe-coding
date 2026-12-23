from concurrent.futures import ThreadPoolExecutor
from io import BytesIO
import json
from pathlib import Path
from secrets import token_hex
from tempfile import TemporaryDirectory
import threading
import unittest
from unittest.mock import patch

from harvest import Trial, LocalServer, HOST
from scoring import Book, Problem, JUDGES


def submission(house, award):
    return dict(house=house, award=str(award), ticket=token_hex(16))


class Rules(unittest.TestCase):
    def setUp(self):
        self.book = Book(":memory:")
        self.addCleanup(self.book.close)

    def score(self, house, award, judge="Ben"):
        return self.book.act(judge, "score", submission(house, award))["id"]

    def total(self, house):
        return next(b["total"] for b in self.book.read()["board"] if b["house"] == house)

    def remove(self, target, role="Owner"):
        preview = self.book.act(role, "preview", dict(target=target))
        self.book.act(role, "remove", dict(target=target, version=preview["version"], ticket=token_hex(16)))
        return preview

    def test_rakes(self):
        self.score(5, 4)
        self.score(5, 2, "Cas")
        self.score(4, "rake", "Ann")
        self.assertEqual(self.total(5), 4)
        self.score(4, "rake")
        self.assertEqual(self.total(5), 0)
        self.score(4, "rake")
        self.score(5, 3)
        self.assertEqual(self.total(5), 3)

    def test_end_of_street(self):
        self.score(1, 4)
        self.score(30, 3)
        self.score(30, "rake")
        self.assertEqual((self.total(1), self.total(30)), (4, 3))
        self.score(29, "rake")
        self.assertEqual(self.total(30), 0)

    def test_hand_and_rake(self):
        self.score(7, "hand")
        self.score(7, "hand")
        self.score(8, 1)
        self.assertEqual(self.total(8), 1)
        self.score(7, "rake")
        self.assertEqual(self.book.read()["waiting"], [7])
        self.score(7, 3, "Ann")
        self.assertEqual(self.total(7), 6)
        self.score(6, "rake")
        self.assertEqual(self.total(7), 0)
        self.score(7, 2)
        self.assertEqual(self.total(7), 2)

    def test_removal_reassigns_hand_and_rake(self):
        self.score(5, 4)
        self.score(5, "hand")
        wrong = self.score(5, 3)
        rake = self.score(4, "rake")
        self.score(5, 2)
        self.assertEqual(self.total(5), 6)
        preview = self.remove(wrong, "Ann")
        self.assertEqual(preview["changes"], [dict(house=5, before=6, total=4)])
        self.assertEqual(self.total(5), 4)
        self.remove(rake)
        self.assertEqual(self.total(5), 8)
        entries = self.book.read()["entries"]
        self.assertEqual(len(entries), 5)
        self.assertEqual(entries[2]["removed_by"], "Ann")
        self.assertEqual(entries[1]["removed_by"], "Owner")
        with self.assertRaises(Problem):
            self.remove(wrong)

    def test_hand_removal_and_stale_preview(self):
        target = self.score(10, "hand")
        self.score(10, 5)
        preview = self.book.act("Ann", "preview", dict(target=target))
        self.score(12, 1)
        with self.assertRaises(Problem):
            self.book.act("Owner", "remove", dict(version=preview["version"], target=target, ticket=token_hex(16)))
        self.assertEqual(self.total(10), 10)
        self.remove(target)
        self.assertEqual(self.total(10), 5)

    def test_tied_leaders(self):
        self.score(13, 5)
        self.score(3, 3)
        self.score(3, 2)
        self.assertEqual(self.book.read()["board"][:2], [dict(house=3, total=5), dict(house=13, total=5)])

    def test_bad_inputs(self):
        for h, a in [(0, 1), (31, 1), (True, 1), (3, 0), (3, 6), (4, "other")]:
            with self.assertRaises(Problem):
                self.score(h, a)
        self.assertEqual(self.book.read()["version"], 0)

    def test_simultaneous_and_repeat(self):
        start = threading.Barrier(3)

        def send(judge):
            start.wait()
            for i in range(30):
                self.score(5, 1, judge)

        with ThreadPoolExecutor(max_workers=3) as pool:
            list(pool.map(send, JUDGES))
        self.assertEqual(self.total(5), 90)
        self.assertEqual([e["id"] for e in self.book.read()["entries"]], list(range(90, 0, -1)))
        data = submission(5, 1)
        a = self.book.act("Ben", "score", data)
        self.assertEqual(a, self.book.act("Ben", "score", data))
        self.assertEqual(self.total(5), 91)

    def test_reopen(self):
        with TemporaryDirectory(dir=Path.cwd()) as temp:
            path = Path(temp) / "test.sqlite3"
            b = Book(path)
            b.act("Ann", "score", submission(1, "hand"))
            b.act("Cas", "score", submission(1, 4))
            b.act("Owner", "remove", dict(target=2, version=2, ticket=token_hex(16)))
            saved = b.read()
            b.close()
            b = Book(path)
            self.assertEqual(b.read(), saved)
            b.close()


class Connection:
    """Feed real HTTP handlers bytes in memory, without a listening port."""
    def __init__(self, request):
        self.request = request
        self.response = bytearray()

    def settimeout(self, timeout):
        pass

    def makefile(self, *args):
        return BytesIO(self.request)

    def sendall(self, data):
        self.response.extend(data)


class Pages(unittest.TestCase):
    def setUp(self):
        def bind(server):
            server.server_port = server.server_address[1]
        with patch.object(LocalServer, "server_bind", bind), patch.object(LocalServer, "server_activate"):
            self.trial = Trial(":memory:")
        self.addCleanup(self.trial.book.close)
        self.addCleanup(self.trial.hall.server_close)
        self.addCleanup(self.trial.private.server_close)

    def request(self, path, role=None, data=None, hall=False, status=200):
        server = self.trial.hall if hall else self.trial.private
        method = "GET" if data is None else "POST"
        body = json.dumps(data) if method == "POST" else ""
        token = self.trial.keys.get(role, "invalid")
        headers = (f"{method} {path} HTTP/1.0\r\nHost: {server.address}\r\n"
                   f"Authorization: Bearer {token}\r\nOrigin: http://{server.address}\r\n"
                   f"Content-Type: application/json\r\nContent-Length: {len(body)}\r\n\r\n")
        connection = Connection((headers + body).encode())
        server.finish_request(connection, (HOST, 12345))
        head, result = bytes(connection.response).split(b"\r\n\r\n", 1)
        self.assertEqual(int(head.split()[1]), status, result)
        return json.loads(result) if b"application/json" in head else result

    def test_permissions(self):
        self.request("/record", status=403)
        self.request("/desk", "Ben", status=403)
        self.request("/score", "Owner", submission(2, 1), status=403)
        self.request("/score", None, submission(2, 1), status=403)
        self.request("/score", "Cas", dict(submission(2, 3), actor="Ann"))
        for role in ("Owner", *JUDGES):
            self.assertEqual(self.request("/record", role)["entries"][0]["actor"], "Cas")
        for role in ("Ben", "Cas"):
            self.request("/remove", role, dict(target=1, version=1, ticket=token_hex(16)), status=403)
            self.request("/preview", role, dict(target=1), status=403)
        self.request("/preview", "Ann", dict(target=1))
        self.request("/remove", "Ann", dict(target=1, version=1, ticket=token_hex(16)))
        self.assertEqual(self.request("/totals", hall=True)[0]["total"], 0)

    def test_hall(self):
        self.request("/score", "Ben", submission(13, 4))
        board = self.request("/totals", hall=True)
        self.assertEqual(len(board), 30)
        self.assertEqual(board[0], dict(house=13, total=4))
        self.assertTrue(all(set(row) == {"house", "total"} for row in board))
        for path in ("/record", "/desk", "/app.js", "/Records/practice.sqlite3"):
            self.request(path, "Owner", hall=True, status=404)
        self.request("/score", "Ann", submission(4, 5), hall=True, status=404)
        for path in ("/", "/hall.js", "/hall.css"):
            asset = self.request(path, hall=True)
            self.assertNotIn(b"Ben", asset)
            self.assertNotIn(b"/record", asset)

    def test_launch(self):
        self.assertEqual(set(self.request("/desk", "Desk")["links"]), {"Ann", "Ben", "Cas", "Owner", "Hall"})
        for path in ("/", "/app.js", "/style.css"):
            self.assertTrue(self.request(path))
