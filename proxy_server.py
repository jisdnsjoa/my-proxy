import http.server
import os

class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Proxy is running!")
    def log_message(self, format, *args):
        print(f"[LOG] {format % args}", flush=True)

PORT = int(os.environ.get("PORT", 10000))
print(f"Starting on port {PORT}", flush=True)
http.server.HTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
