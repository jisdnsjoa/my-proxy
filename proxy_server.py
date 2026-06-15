from http.server import BaseHTTPRequestHandler, HTTPServer
import urllib.request
import urllib.error
import os

class ProxyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/' or self.path == '':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            html = '''<html><body style="font-family:Arial;max-width:600px;margin:50px auto;text-align:center">
            <h2>My Web Proxy</h2>
            <form method="GET" action="/fetch">
            <input name="url" placeholder="Enter website URL e.g. https://google.com" style="width:80%;padding:10px">
            <button type="submit" style="padding:10px 20px;background:blue;color:white;border:none">Go</button>
            </form></body></html>'''
            self.wfile.write(html.encode())
        elif self.path.startswith('/fetch'):
            from urllib.parse import urlparse, parse_qs
            query = parse_qs(urlparse(self.path).query)
            url = query.get('url', [''])[0]
            try:
                req = urllib.request.urlopen(url, timeout=10)
                content = req.read()
                self.send_response(200)
                self.end_headers()
                self.wfile.write(content)
            except Exception as e:
                self.send_response(500)
                self.end_headers()
                self.wfile.write(f"Error: {str(e)}".encode())

    def log_message(self, format, *args):
        print(f"[LOG] {format % args}", flush=True)

PORT = int(os.environ.get("PORT", 10000))
print(f"Starting on port {PORT}", flush=True)
HTTPServer(("0.0.0.0", PORT), ProxyHandler).serve_forever()
