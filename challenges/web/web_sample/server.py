import html
import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

FLAG = os.environ.get("FLAG", "CTF{sample_web_flag_default}")
PORT = 8000

HOME = """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><title>CTFd Compose Web Sample</title></head>
<body>
  <h1>Welcome to CTFd-Compose Web Challenge</h1>
  <p>Nothing to see on the homepage.</p>
  <p>Maybe the crawlers know a place we do not?</p>
</body>
</html>
"""


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == "/":
            self.respond(200, HOME, "text/html; charset=utf-8")
        elif self.path == "/robots.txt":
            self.respond(200, "User-agent: *\nDisallow: /secret\n", "text/plain; charset=utf-8")
        elif self.path == "/secret":
            self.respond(200, f"Here is your flag: {FLAG}\n", "text/plain; charset=utf-8")
        else:
            self.respond(404, "Not found\n", "text/plain; charset=utf-8")

    def respond(self, status, body, content_type):
        payload = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt, *args):
        print(f"[web_sample] {html.escape(fmt % args)}", flush=True)


if __name__ == "__main__":
    print(f"[web_sample] listening on 0.0.0.0:{PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()
