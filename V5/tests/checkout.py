"""Smoke-test a Git checkout without the native build cache. Python 3.9+ and optional Node.js."""
import json
import shutil
import subprocess
import sys
import tempfile
import threading
from http.client import HTTPConnection
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import dev


def request(server, path, expected=200, method='GET'):
    conn = HTTPConnection(*server.server_address, timeout=15)
    try:
        conn.request(method, path)
        res = conn.getresponse()
        assert res.status == expected, (path, res.status)
        data = res.read()
        if expected == 200:
            assert res.getheader('Cache-Control') == 'no-store'
            assert int(res.getheader('Content-Length')) == len(data) or method == 'HEAD'
        return data
    finally:
        conn.close()


def preview(scene, sandbox):
    guide, flight, buffers = scene
    original = dev.publish.SRC
    dev.publish.SRC = sandbox / 'web'
    try:
        with dev.make_server(scene, 0) as server:
            thread = threading.Thread(target=server.serve_forever, daemon=True)
            thread.start()
            try:
                expected = dev.publish.render(guide, flight, {}).encode('utf8')
                assert request(server, '/') == expected == request(server, '/index.html?v=1')
                assert not request(server, '/', method='HEAD')
                for name, raw in buffers.items():
                    assert request(server, '/' + name) == raw
                for path in ('/.git/config', '/work/master/signature.txt', '/../README.md'):
                    request(server, path, 404)
                css = dev.publish.SRC / 'style.css'
                css.write_bytes(css.read_bytes() + b'\n/* reload-test */\n')
                assert b'/* reload-test */' in request(server, '/')
                assert b'/* reload-test */' in dev.standalone(*scene)
            finally:
                server.shutdown()
                thread.join()
    finally:
        dev.publish.SRC = original


def run():
    scene = dev.read_scene()
    guide, flight, buffers = scene
    raw = dev.standalone(*scene)
    assert raw == dev.PAGE.read_bytes(), 'Run dev.py --export after editing the browser code'
    assert len(guide['places']) == 54 and flight['hz'] == 20
    routes = guide['itineraries']
    assert len({r['id'] for r in routes}) == len(routes) == 42
    assert all(len(r['line']) > 1 for r in routes)
    with tempfile.TemporaryDirectory() as folder:
        sandbox = Path(folder)
        shutil.copytree(ROOT / 'web', sandbox / 'web', ignore=shutil.ignore_patterns('__pycache__'))
        (sandbox / dev.PAGE.name).write_bytes(raw)
        preview(scene, sandbox)
        print('Standalone page, preview, reload and resource access passed.', flush=True)
        if not shutil.which('node'):
            print('Node.js unavailable. Skipped the five movement tests.')
            return
        pack = sandbox / 'work' / 'pack'
        pack.mkdir(parents=True)
        for name, data in buffers.items():
            (pack / name).write_bytes(data)
        (pack.parent / 'guide.json').write_text(json.dumps(guide), encoding='utf8')
        for case in ('nav', 'motion', 'traverse', 'handover', 'graded'):
            subprocess.run(['node', str(ROOT / 'tests' / (case + '.cjs'))], cwd=sandbox, check=True)


if __name__ == '__main__':
    run()
