#!/usr/bin/env python3
"""For the checks only: serves this site at / and a copy of Sinulog Duty at /sinulog-duty/, as on the real address. python3 checks/serve.py <folder of sinulog-duty>
The pages' own safety rule (Content-Security-Policy) stays on; only the pretend Firebase on this computer is added to it."""
import http.server, os, sys
SITE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); DUTY = os.path.abspath(sys.argv[1])
class H(http.server.SimpleHTTPRequestHandler):
    def translate_path(self, path):
        p = path.split('?')[0].split('#')[0]; r, base = (p[len('/sinulog-duty'):], DUTY) if p.startswith('/sinulog-duty/') else (p, SITE)
        self.directory = base; return super().translate_path(r)
    def do_GET(self):
        f = self.translate_path(self.path); f = os.path.join(f, 'index.html') if os.path.isdir(f) and self.path.split('?')[0].endswith('/') else f
        if f.startswith(SITE) and f.endswith('.html') and os.path.exists(f):
            b = open(f).read().replace("connect-src 'self'", "connect-src 'self' http://127.0.0.1:*").replace('frame-src ', 'frame-src http://127.0.0.1:* ').encode(); self.send_response(200); self.send_header('Content-Type', 'text/html'); self.send_header('Content-Length', str(len(b))); self.end_headers(); self.wfile.write(b); return
        super().do_GET()
    def log_message(self, *a): pass
http.server.ThreadingHTTPServer(('127.0.0.1', 5174), H).serve_forever()
