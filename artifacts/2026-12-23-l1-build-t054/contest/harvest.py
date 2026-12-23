"""Offline trial. Run with python3 harvest.py from any directory."""
import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import sqlite3
import threading
import webbrowser

from scoring import Book, JUDGES, Problem

ROOT = Path(__file__).resolve().parent
HOST = "127.0.0.1"


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def setup(self):
        super().setup()
        self.connection.settimeout(5)

    def send(self, content, kind="application/json", status=200):
        if not isinstance(content, bytes):
            content = json.dumps(content, ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Cross-Origin-Resource-Policy", "same-origin")
        self.send_header("Content-Security-Policy",
                         "default-src 'self'; object-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'")
        self.end_headers()
        self.wfile.write(content)

    def do_GET(self):
        try:
            if self.headers.get("Host") != self.server.address:
                raise Problem("Local requests only.", 403)
            if self.path in self.assets and self.command == "GET":
                name, kind = self.assets[self.path]
                return self.send((ROOT / "web" / name).read_bytes(), kind)
            self.send(self.request_data())
        except Problem as error:
            self.send({"error": str(error)}, status=error.status)
        except (OSError, sqlite3.Error):
            self.send({"error": "Cannot read or save. Check the record and use paper."}, status=503)

    do_POST = do_GET


class Hall(Handler):
    assets = {"/": ("hall.html", "text/html"), "/hall.css": ("hall.css", "text/css"),
              "/hall.js": ("hall.js", "text/javascript")}

    def request_data(self):
        if self.command == "GET" and self.path == "/totals":
            return self.server.book.read()["board"]
        raise Problem("Unavailable.", 404)


class Private(Handler):
    assets = {"/": ("index.html", "text/html"), "/style.css": ("style.css", "text/css"),
              "/app.js": ("app.js", "text/javascript")}

    def request_data(self):
        auth = self.headers.get("Authorization")
        role = self.server.roles.get(auth)
        if not role:
            raise Problem("Open a fresh window from the current private start page.", 403)
        if self.command == "GET" and self.path == "/desk":
            if role != "Desk":
                raise Problem("Only the private start page can open new windows.", 403)
            return {"links": self.server.links, "name": self.server.name}
        if role == "Desk":
            raise Problem("Choose a window.", 403)
        if self.command == "GET" and self.path == "/record":
            return dict(self.server.book.read(), role=role, name=self.server.name)
        if self.command == "POST" and self.path in ("/score", "/preview", "/remove"):
            if self.headers.get("Origin") != "http://" + self.server.address:
                raise Problem("Open this window again.", 403)
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 1024 or self.headers.get_content_type() != "application/json":
                    raise ValueError()
                data = json.loads(self.rfile.read(length))
            except (ValueError, RecursionError):
                raise Problem("Invalid submission.")
            return self.server.book.act(role, self.path[1:], data)
        raise Problem("Unavailable.", 404)


class LocalServer(ThreadingHTTPServer):
    daemon_threads = False

    def __init__(self, port, handler, book):
        super().__init__((HOST, port), handler)
        self.address = f"{HOST}:{self.server_port}"
        self.book = book


class Trial:
    def __init__(self, path, private_port=8765, hall_port=8766):
        self.book = Book(path)
        self.hall = LocalServer(hall_port, Hall, self.book)
        self.private = LocalServer(private_port, Private, self.book)
        self.private.name = Path(path).stem
        self.keys = {r: secrets.token_urlsafe(32) for r in ("Desk", "Owner", *JUDGES)}
        self.private.roles = {"Bearer " + token: role for role, token in self.keys.items()}
        self.private.links = {r: "/#" + self.keys[r] for r in ("Owner", *JUDGES)}
        self.private.links["Hall"] = "http://" + self.hall.address + "/"
        self.url = "http://" + self.private.address + "/#desk." + self.keys["Desk"]

    def start(self):
        for server in (self.hall, self.private):
            threading.Thread(target=server.serve_forever, daemon=True).start()

    def stop(self):
        for server in (self.hall, self.private):
            server.shutdown()
            server.server_close()
        self.book.close()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--book", default="practice", help="Record name, e.g. practice2")
    parser.add_argument("--open", action="store_true", help="Open the private start page")
    args = parser.parse_args()
    if not re.fullmatch("[a-zA-Z0-9_-]{1,40}", args.book):
        parser.error("Use 1–40 letters, numbers, underscores or dashes.")
    os.umask(0o077)
    folder = ROOT / "Records"
    try:
        folder.mkdir(exist_ok=True)
        trial = Trial(folder / (args.book + ".sqlite3"))
    except (OSError, sqlite3.Error) as exc:
        raise SystemExit(f"Could not start. Check for another running trial and a writable folder.\n{exc}")
    trial.start()
    print(f"Harvest • {args.book} • made-up scores only\n"
          f"Private start page (keep this link to yourself)\n{trial.url}\n\n"
          "Leave this window open. Press Control-C here to stop.", flush=True)
    try:
        if args.open:
            webbrowser.open(trial.url)
        threading.Event().wait()
    except KeyboardInterrupt:
        print("\nStopping. Accepted entries are saved.")
    finally:
        trial.stop()


if __name__ == "__main__":
    main()
