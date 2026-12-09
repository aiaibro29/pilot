# Живой сервер для телефона: раздаёт deploy/ и пересобирает его,
# как только меняется demo/pilot.html. Правки видны при следующем открытии приложения.
import http.server, os, pathlib, subprocess, sys, threading

ROOT = pathlib.Path(__file__).parent
SRC, OUT = ROOT / 'demo/pilot.html', ROOT / 'deploy/index.html'
lock = threading.Lock()

def rebuild_if_needed():
    with lock:
        if not OUT.exists() or SRC.stat().st_mtime > OUT.stat().st_mtime:
            subprocess.run([sys.executable, '-I', str(ROOT / 'build-deploy.py')], check=True)

class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **kw): super().__init__(*a, directory=str(ROOT / 'deploy'), **kw)
    def do_GET(self):
        if self.path.split('?')[0] in ('/', '/index.html'): rebuild_if_needed()
        super().do_GET()
    def end_headers(self):
        self.send_header('Cache-Control', 'no-cache')  # всегда свежая версия
        super().end_headers()

port = int(sys.argv[1]) if len(sys.argv) > 1 else 8790
print(f'serving on {port}', flush=True)
http.server.ThreadingHTTPServer(('0.0.0.0', port), Handler).serve_forever()
