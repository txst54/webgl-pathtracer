"""Build stale acceleration structures and serve only on loopback."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import subprocess
import sys

if __name__ == '__main__':
    os.chdir(Path(__file__).resolve().parent)
    for script, names in [('corridor.py', ('corridor','bleed')), ('build.py', ('arcade','pond'))]:
        sources = [Path(x) for x in {script,'build.py','geometry.py','models.py'}] + list(Path('models').iterdir())
        newest = max(p.stat().st_mtime for p in sources)
        outputs = [Path('gardens',name+'.json') for name in names]
        if any(not p.exists() or p.stat().st_mtime < newest for p in outputs):
            subprocess.run([sys.executable,script],check=True)
    port = int(sys.argv[1]) if len(sys.argv)>1 else 8000
    with ThreadingHTTPServer(('127.0.0.1',port), SimpleHTTPRequestHandler) as server:
        print(f'http://localhost:{port}/',flush=True)
        server.serve_forever()
