#!/usr/bin/env python3
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import os, webbrowser, threading, time

ROOT = Path(__file__).resolve().parent
os.chdir(ROOT)

class Handler(SimpleHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

port = 8765
while True:
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
        break
    except OSError:
        port += 1

url = f"http://127.0.0.1:{port}/"
print("ChemOlymp 9 запущен:", url)
print("Чтобы остановить сервер, нажми Ctrl+C в этом окне терминала.")
threading.Timer(0.8, lambda: webbrowser.open(url)).start()
try:
    server.serve_forever()
except KeyboardInterrupt:
    print("\nРабота ChemOlymp 9 завершена.")
finally:
    server.server_close()
