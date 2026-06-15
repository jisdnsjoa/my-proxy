import http.server
import urllib.request
import urllib.error
import os
import threading


class ProxyHandler(http.server.BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        print(f"[PROXY] {self.address_string()} - {format % args}", flush=True)

    def do_GET(self):
        self._handle_request("GET")

    def do_POST(self):
        self._handle_request("POST")

    def do_HEAD(self):
        self._handle_request("HEAD")

    def do_CONNECT(self):
        # For HTTPS tunneling
        self.send_error(405, "CONNECT not supported")

    def _handle_request(self, method):
        url = self.path

        if not url.startswith("http"):
            # Health check - return OK for root path
            if url == "/" or url == "":
                self.send_response(200)
                self.send_header("Content-Type", "text/plain")
                self.end_headers()
                self.wfile.write(b"Proxy server is running!")
                return
            url = "http://" + url

        print(f"[PROXY] Forwarding {method}: {url}", flush=True)

        try:
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length) if content_length > 0 else None

            req = urllib.request.Request(url, data=body, method=method)

            skip_headers = {"host", "proxy-connection", "connection"}
            for key, value in self.headers.items():
                if key.lower() not in skip_headers:
                    req.add_header(key, value)

            with urllib.request.urlopen(req, timeout=15) as response:
                self.send_response(response.status)
                for key, value in response.headers.items():
                    if key.lower() not in ("transfer-encoding",):
                        self.send_header(key, value)
                self.end_headers()
                self.wfile.write(response.read())

        except urllib.error.HTTPError as e:
            self.send_error(e.code, str(e.reason))
        except urllib.error.URLError as e:
            self.send_error(502, f"Bad Gateway: {str(e.reason)}")
        except Exception as e:
            self.send_error(500, f"Proxy Error: {str(e)}")


def run_proxy():
    # Render sets the PORT environment variable
    port = int(os.environ.get("PORT", 8080))
    host = "0.0.0.0"

    server = http.server.ThreadingHTTPServer((host, port), ProxyHandler)
    print(f"{'='*50}", flush=True)
    print(f"  Proxy Server Running!", flush=True)
    print(f"  Listening on {host}:{port}", flush=True)
    print(f"{'='*50}", flush=True)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[PROXY] Shutting down...")
        server.shutdown()


if __name__ == "__main__":
    run_proxy()
