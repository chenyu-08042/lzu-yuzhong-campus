"""Edit the V4 browser tour without the native renderer, Python dependencies or a build cache."""
import argparse
import base64
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit

from web import publish

PAGE = publish.ROOT / '榆中漫游.html'
TYPES = {'.wasm': 'application/wasm', '.jpg': 'image/jpeg', '.webp': 'image/webp'}


def read_scene(path=PAGE):
    """Parse just the JSON values. The downloaded page is never executed by Python."""
    html = path.read_text(encoding='utf-8')
    marker = '<script>const GUIDE='
    cursor = html.index(marker) + len(marker)
    values = []
    decoder = json.JSONDecoder()
    for delimiter in (',FLIGHT=', ',INLINE=', ';</script>'):
        value, cursor = decoder.raw_decode(html, cursor)
        if not html.startswith(delimiter, cursor):
            raise ValueError('无法识别网页中的场景数据，请检查榆中漫游.html')
        values.append(value)
        cursor += len(delimiter)
    guide, flight, inline = values
    if set(inline) != set(publish.RESOURCES):
        raise ValueError('漫游资源与当前版本不匹配')
    buffers = {key: base64.b64decode(data, validate=True) for key, data in inline.items()}
    if not guide['places'] or not flight['poses'] or not all(buffers.values()):
        raise ValueError('场景数据不完整')
    return guide, flight, buffers


def standalone(guide, flight, buffers):
    inline = {key: publish.encode(content) for key, content in buffers.items()}
    return publish.render(guide, flight, inline).encode('utf-8')


def make_server(scene, port):
    guide, flight, buffers = scene

    class TourHandler(BaseHTTPRequestHandler):
        def do_HEAD(self):
            self.do_GET()

        def do_GET(self):
            path = urlsplit(self.path).path
            if path in ('/', '/index.html'):
                try:
                    body = publish.render(guide, flight, {}).encode('utf-8')
                except (OSError, ValueError) as exc:
                    print(f'请检查 web/ 源码：{exc}', flush=True)
                    self.send_error(500, 'Check the web sources and refresh.')
                    return
                content_type = 'text/html; charset=utf-8'
            elif path[1:] in publish.RESOURCES:
                body = buffers[path[1:]]
                content_type = TYPES.get(Path(path).suffix, 'application/octet-stream')
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.end_headers()
            if self.command != 'HEAD':
                try:
                    self.wfile.write(body)
                except (ConnectionResetError, BrokenPipeError):
                    pass  # A refresh can cancel outstanding scene requests.

    return ThreadingHTTPServer(('127.0.0.1', port), TourHandler)


def main():
    parser = argparse.ArgumentParser(description='用当前 web/ 源码和已有场景预览漫游。保存后刷新浏览器即可。')
    parser.add_argument('--port', type=int, default=4173, help='本机预览端口，默认 4173')
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--check', action='store_true', help='确认离线网页与源码一致')
    group.add_argument('--export', action='store_true', help='将更新写回榆中漫游.html')
    group.add_argument('--static', action='store_true', help='导出独立网站到 work/dist/')
    args = parser.parse_args()
    try:
        scene = read_scene()
    except FileNotFoundError:
        parser.error('缺少 V4/榆中漫游.html。请从 Git 恢复，或先在 V4 内运行 python build.py web。')
    except (ValueError, KeyError, TypeError) as exc:
        parser.error(f'无法读取离线场景：{exc}')
    guide, flight, buffers = scene
    if args.static:
        publish.write_static(publish.WORK / 'dist', publish.render(guide, flight, {}), buffers)
        return
    if args.check or args.export:
        raw = standalone(*scene)
        if raw == PAGE.read_bytes():
            print(f'源码和离线网页一致，含 {len(guide["places"])} 个地点、{len(buffers)} 个资源。')
        elif args.check:
            parser.error('网页源码已更改，请运行 dev.py --export 更新离线页。')
        else:
            temp = PAGE.with_suffix('.html.working')
            temp.write_bytes(raw)
            temp.replace(PAGE)
            print(f'已更新 {PAGE}')
        return
    if not 0 <= args.port <= 65535:
        parser.error('端口应在 0 到 65535 之间。')
    try:
        server = make_server(scene, args.port)
    except OSError as exc:
        parser.error(f'本机预览启动失败，请尝试 --port 4174。{exc}')
    with server:
        print(f'打开 http://127.0.0.1:{server.server_port}/ ，修改 web/ 后刷新。Ctrl+C 停止。', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
