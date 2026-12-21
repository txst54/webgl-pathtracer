"""Build stale scene files and serve only on loopback."""
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import os
import sys

ROOT = Path(__file__).resolve().parent


def stale():
    """Names of the scenes that are missing or older than any build input."""
    from scenes.build.__main__ import OUTPUT, SCENES
    inputs = [*ROOT.glob('scenes/build/*.py'), *ROOT.glob('gpukit/*.py'), *ROOT.glob('scenes/models/*')]
    newest = max(p.stat().st_mtime for p in inputs)
    outputs = {name: OUTPUT / (name+'.json') for name in SCENES}
    return [name for name, p in outputs.items() if not p.exists() or p.stat().st_mtime < newest]


if __name__ == '__main__':
    os.chdir(ROOT)
    if not (ROOT / 'gpukit/scenefile.py').exists() or not (ROOT / 'wgpudl/dist').exists():
        sys.exit('Missing submodules. Run: git submodule update --init')
    for name in stale():
        from scenes.build.__main__ import build
        build(name)
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8000
    with ThreadingHTTPServer(('127.0.0.1', port), SimpleHTTPRequestHandler) as server:
        print(f'http://localhost:{port}/', flush=True)
        server.serve_forever()
