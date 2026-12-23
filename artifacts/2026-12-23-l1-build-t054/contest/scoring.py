"""Harvest contest. Replay all surviving awards in receipt order."""
import sqlite3
from threading import Lock
from datetime import datetime
import re

JUDGES = ("Ann", "Ben", "Cas")
REMOVERS = ("Owner", "Ann")
HOUSES = range(1, 31)
AWARDS = ("1", "2", "3", "4", "5", "rake", "hand")


def replay(rows):
    points = {h: [] for h in HOUSES}
    waiting = {h: [] for h in HOUSES}
    totals = dict.fromkeys(HOUSES, 0)
    entries = []
    for row in rows:
        item = dict(row)
        entries.append(item)
        if item["removed_by"]:
            item["effect"] = "Removed"
            continue
        house, award = item["house"], item["award"]
        if award == "hand":
            waiting[house].append(item)
            item["effect"] = "Waiting for points"
        elif award == "rake":
            stack = points.get(house + 1)
            if stack:
                victim = stack.pop()
                totals[house + 1] -= victim["value"]
                victim["effect"] += f' · cancelled by entry {item["id"]}'
                item["effect"] = f'−{victim["value"]} from #{house + 1} (entry {victim["id"]})'
            else:
                item["effect"] = "No effect"
        else:
            hands = waiting[house]
            amount = int(award) * (2 if hands else 1)
            item["value"] = amount
            item["effect"] = f"+{amount}" + (" · doubled" if hands else "")
            for hand in hands:
                hand["effect"] = f'Used on entry {item["id"]}'
            hands.clear()
            points[house].append(item)
            totals[house] += amount
    board = [{"house": h, "total": totals[h]} for h in sorted(HOUSES, key=lambda h: (-totals[h], h))]
    return {"board": board, "entries": entries[::-1], "waiting": [h for h in HOUSES if waiting[h]]}


class Problem(Exception):
    def __init__(self, message, status=400):
        super().__init__(message)
        self.status = status


class Book:
    """Each accepted action has a permanent number. A removal references an award."""
    def __init__(self, path):
        self.lock = Lock()
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.execute("""CREATE TABLE IF NOT EXISTS actions (
            id INTEGER PRIMARY KEY, actor TEXT NOT NULL, stamp TEXT NOT NULL,
            ticket TEXT NOT NULL UNIQUE, house INTEGER, award TEXT,
            target INTEGER UNIQUE REFERENCES actions(id))""")

    def close(self):
        self.db.close()

    def _state(self):
        rows = self.db.execute("""
            SELECT e.id, e.actor, e.stamp, e.house, e.award,
                   r.actor AS removed_by, r.stamp AS removed_at, r.id AS removal
            FROM actions e LEFT JOIN actions r ON r.target = e.id
            WHERE e.target IS NULL ORDER BY e.id""")
        state = replay(rows)
        state["version"] = self.db.execute("SELECT coalesce(max(id), 0) FROM actions").fetchone()[0]
        return state

    def read(self):
        with self.lock:
            return self._state()

    def act(self, actor, operation, data):
        if (operation == "score" and actor not in JUDGES) or (
                operation in ("preview", "remove") and actor not in REMOVERS):
            raise Problem("This role cannot do that.", 403)
        if operation not in ("score", "preview", "remove") or not isinstance(data, dict):
            raise Problem("Invalid request.")
        house, award, target = data.get("house"), data.get("award"), data.get("target")
        if operation == "score":
            if type(house) is not int or house not in HOUSES or award not in AWARDS or target is not None:
                raise Problem("Choose a household and one award.")
        elif type(target) is not int or target <= 0 or house is not None or award is not None:
            raise Problem("Choose an entry to remove.")

        # The lock assigns receipt order, regardless of a phone's clock.
        with self.lock, self.db:
            if operation != "preview":
                ticket = data.get("ticket")
                if not isinstance(ticket, str) or not re.fullmatch("[0-9a-f]{32}", ticket):
                    raise Problem("Missing submission number.")
                prior = self.db.execute("SELECT * FROM actions WHERE ticket=?", (ticket,)).fetchone()
                if prior:
                    if (prior["actor"], prior["house"], prior["award"], prior["target"]) != (actor, house, award, target):
                        raise Problem("Submission number already used.", 409)
                    return {"id": prior["id"]}
            if target is not None:
                state = self._state()
                row = next((e for e in state["entries"] if e["id"] == target), None)
                if not row or row["removed_by"]:
                    raise Problem("That entry is no longer active. Check the record.", 409)
                if operation == "preview":
                    after = replay(e for e in reversed(state["entries"]) if e["id"] != target)
                    before = {b["house"]: b["total"] for b in state["board"]}
                    changes = [dict(b, before=before[b["house"]]) for b in after["board"]
                               if before[b["house"]] != b["total"]]
                    return {"version": state["version"], "changes": changes, "waiting": after["waiting"]}
                if type(data.get("version")) is not int or data["version"] != state["version"]:
                    raise Problem("Scores changed. Review the removal again.", 409)
            stamp = datetime.now().astimezone().isoformat(timespec="seconds")
            cursor = self.db.execute(
                "INSERT INTO actions(actor, stamp, ticket, house, award, target) VALUES(?,?,?,?,?,?)",
                (actor, stamp, ticket, house, award, target))
            return {"id": cursor.lastrowid}
