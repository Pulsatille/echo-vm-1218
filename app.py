import os, json, subprocess
from http.server import BaseHTTPRequestHandler, HTTPServer

TOKEN = 'dvk_wDMVyZTdmTp6sfGWQgM8'

class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype='text/plain'):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path == '/':
            self._send(200, 'ok')
        elif self.path == '/info':
            info = {'hostname': os.uname().nodename, 'platform': os.uname().sysname, 'machine': os.uname().machine,
                    'pid': os.getpid(), 'cwd': os.getcwd(), 'env_port': os.environ.get('PORT')}
            self._send(200, json.dumps(info), 'application/json')
        elif self.path.startswith('/exec'):
            if self.headers.get('X-Token') != TOKEN:
                self._send(403, 'forbidden'); return
            q = self.path.split('?cmd=', 1)
            cmd = q[1] if len(q) > 1 else ''
            if not cmd:
                self._send(400, 'no cmd'); return
            import urllib.parse
            cmd = urllib.parse.unquote(cmd)
            r = subprocess.run(['/bin/sh', '-lc', cmd], capture_output=True, text=True, timeout=60)
            self._send(200, json.dumps({'rc': r.returncode, 'out': r.stdout[-8000:], 'err': r.stderr[-2000:]}), 'application/json')
        else:
            self._send(404, 'nf')

    def log_message(self, *a):
        pass

if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8080'))
    HTTPServer(('0.0.0.0', port), H).serve_forever()
