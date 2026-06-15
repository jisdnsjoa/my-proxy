import http.server
import urllib.request
import urllib.error
import socket
import threading


class ProxyHandler(http.server.BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        print(f"[PROXY] {self.address_string()} - {format % args}")

    def do_GET(self):
        self._handle_request("GET")

    def do_POST(self):
        self._handle_request("POST")

    def do_HEAD(self):
        self._handle_request("HEAD")

    def _handle_request(self, method):
        url = self.path

        # Make sure URL has a scheme
        if not url.startswith("http"):
            url = "http://" + url

        print(f"[PROXY] Forwarding {method}: {url}")

        try:
            # Build the request
            content_length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(content_length) if content_length > 0 else None

            req = urllib.request.Request(url, data=body, method=method)

            # Forward headers (skip proxy-specific ones)
            skip_headers = {"host", "proxy-connection", "connection"}
            for key, value in self.headers.items():
                if key.lower() not in skip_headers:
                    req.add_header(key, value)

            # Make the request
            with urllib.request.urlopen(req, timeout=15) as response:
                self.send_response(response.status)

                # Forward response headers
                for key, value in response.headers.items():
                    if key.lower() not in ("transfer-encoding",):
                        self.send_header(key, value)
                self.end_headers()

                # Forward response body
                self.wfile.write(response.read())

        except urllib.error.HTTPError as e:
            self.send_error(e.code, str(e.reason))
        except urllib.error.URLError as e:
            self.send_error(502, f"Bad Gateway: {str(e.reason)}")
        except Exception as e:
            self.send_error(500, f"Proxy Error: {str(e)}")


def run_proxy(host="127.0.0.1", port=8080):
    server = http.server.ThreadingHTTPServer((host, port), ProxyHandler)
    print("=" * 50)
    print(f"  🌐 Proxy Server Running!")
    print(f"  Address : http://{host}:{port}")
    print(f"  Use this as your HTTP proxy in browser settings")
    print("=" * 50)
    print("  Press Ctrl+C to stop\n")

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[PROXY] Shutting down...")
        server.shutdown()


if __name__ == "__main__":
    HOST = "127.0.0.1"  # Change to "0.0.0.0" to allow other devices on network
    PORT = 8080          # Change port if needed
    run_proxy(HOST, PORT)
