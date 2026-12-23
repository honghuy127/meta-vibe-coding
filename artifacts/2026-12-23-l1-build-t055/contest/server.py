"""Offline Harvest. Only accepts connections on this Mac."""
import json
import sqlite3
import sys
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from scoring import Book, Invalid, ROLES, require

ROOT = Path(__file__).resolve().parent
HOST, PORT = '127.0.0.1', 8765
FILES = {'style.css': 'text/css', 'app.js': 'text/javascript', 'harvest.svg': 'image/svg+xml',
         'index.html': 'text/html', 'paper.html': 'text/html'}


class Handler(BaseHTTPRequestHandler):
    timeout = 6

    def log_message(self, *args):
        pass

    def send(self, body, mime='application/json', code=200, filename=None):
        if mime == 'application/json':
            body = json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', mime + '; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Content-Security-Policy', "default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        if filename:
            self.send_header('Content-Disposition', 'attachment; filename="{}"'.format(filename))
        self.end_headers()
        self.wfile.write(body)

    def route(self):
        host = self.headers.get('Host', '')
        require(host in ('127.0.0.1:' + str(PORT), 'localhost:' + str(PORT)), 'Use the local address.')
        require(self.headers.get('Origin', 'http://' + host) == 'http://' + host, 'Use the local screen.')
        path = urlsplit(self.path).path.strip('/')
        book = self.server.book
        if self.command == 'POST':
            require(path.startswith('api/') and self.headers.get_content_type() == 'application/json',
                    'Invalid request.')
            length = int(self.headers.get('Content-Length', '0'))
            require(0 < length < 2048, 'Check the entry.')
            return self.send(book.write(path[4:], json.loads(self.rfile.read(length))))
        if path.startswith('api/'):
            return self.send(book.read(path[4:]))
        if path.startswith('saved/') and path[6:].isdigit():
            number = int(path[6:])
            return self.send(book.export(number), 'text/csv', filename='Harvest-{}.csv'.format(number))
        if not path or path in ROLES:
            path = 'index.html'
        if path in FILES:
            return self.send((ROOT / 'web' / path).read_bytes(), FILES[path])
        self.send({'error': 'Unknown screen.'}, code=404)

    def do_GET(self):
        try:
            self.route()
        except Invalid as error:
            self.send({'error': str(error)}, code=400)
        except (ValueError, OverflowError, RecursionError):
            self.send({'error': 'Invalid entry.'}, code=400)
        except (sqlite3.Error, OSError) as error:
            print('Local error:', error)
            self.send({'error': 'Check the Mac and use paper until scoring is working.'}, code=503)

    do_POST = do_GET


def main():
    try:
        server = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError as error:
        sys.exit('Cannot start the local server. Is Harvest already running? ' + str(error))
    with server:
        server.book = Book(ROOT / 'harvest.sqlite3')
        url = 'http://{}:{}/'.format(HOST, PORT)
        print('Open', url, 'on this Mac. Keep this window open. Press Control-C here to stop.', flush=True)
        if '--open' in sys.argv:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            print('Stopped. Entries are saved in the Harvest folder.')
        finally:
            server.server_close()
            server.book.db.close()


if __name__ == '__main__':
    main()
