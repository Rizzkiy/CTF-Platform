import re
from urllib.parse import urlparse
from flask import Flask, request, redirect, render_template_string
import requests

app = Flask(__name__)

# ponytail: naive substring blacklist — blocks direct internal access but
# never re-validates the URL after redirects are followed.
# Intended vuln: SSRF filter bypass via open-redirect chain (/jump).
BLOCKED = ["internal", "127.0.0.1", "localhost", "169.254", "metadata", "0.0.0.0", "::1"]

HOME = """<!doctype html><html><head><meta charset="utf-8"><title>Owl Proxy — Link Preview</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}body{font-family:Inter,system-ui,sans-serif;background:#0b0e14;color:#e6e6e6;min-height:100vh}
nav{display:flex;justify-content:space-between;align-items:center;padding:18px 40px;background:#12151d;border-bottom:1px solid #1e232e}
.hero{max-width:780px;margin:40px auto;padding:0 20px}
.card{background:#12151d;border:1px solid #1e232e;border-radius:14px;padding:24px;margin-top:20px}
input{width:100%;padding:12px;border-radius:8px;border:1px solid #2a3347;background:#0b0e14;color:#fff;margin-top:10px}
button{padding:12px 20px;border-radius:8px;border:none;background:#8ab4f8;color:#0b0e14;font-weight:700;cursor:pointer;margin-top:12px}
pre{background:#0b0e14;border:1px solid #2a3347;padding:14px;border-radius:8px;overflow:auto;font-size:12px;color:#9aa0a6;white-space:pre-wrap;margin-top:12px}
.hint{color:#5f6368;font-size:12px;margin-top:10px}
code{background:#0b0e14;border:1px solid #2a3347;padding:2px 6px;border-radius:6px;font-size:12px}
a{color:#8ab4f8}
</style></head><body>
<nav><b>🦉 OWL Proxy — Link Preview</b><span style="color:#5f6368;font-size:13px">Fetch any URL</span></nav>
<div class="hero">
<div class="card">
<h2>Preview URL</h2>
<p style="color:#9aa0a6;margin-top:6px">Enter a URL and the server will fetch it for you. Preview follows redirects automatically.</p>
<form method="POST" action="/fetch">
<input name="url" placeholder="https://example.com" required value="{{url}}">
<button>Fetch</button>
</form>
<p class="hint">Only <code>http://</code> and <code>https://</code> allowed. Internal and cloud-metadata hosts are blocked.</p>
{% if fetched is not none %}
<h3 style="margin-top:18px">Result</h3>
<pre>{{fetched}}</pre>
{% endif %}
{% if error %}
<div style="margin-top:14px;padding:12px;background:#2a1a1a;border:1px solid #5a2d2d;color:#ff6b6b;border-radius:8px">{{error}}</div>
{% endif %}
</div>
<div class="card">
<h3>Link Relay</h3>
<p style="color:#9aa0a6;margin-top:8px">Share short relay links with your friends. Example relay:</p>
<p style="margin-top:8px"><code>http://web:5000/jump?to=https://example.com</code></p>
<p class="hint">The relay just redirects to the target. Try previewing a relay link above.</p>
</div>
</div>
</body></html>"""


@app.route("/", methods=["GET"])
def index():
    return render_template_string(HOME, fetched=None, error=None, url="")


@app.route("/fetch", methods=["POST"])
def fetch():
    url = request.form.get("url", "").strip()
    if not url:
        return render_template_string(HOME, fetched=None, error="URL required", url=url), 400
    if not (url.startswith("http://") or url.startswith("https://")):
        return render_template_string(HOME, fetched=None, error="Only http:// and https:// allowed", url=url), 400
    lowered = url.lower()
    try:
        host = (urlparse(url).hostname or "").lower()
    except Exception:
        host = ""
    for b in BLOCKED:
        if b in host:
            return render_template_string(HOME, fetched=None, error=f"Blocked host: {b} is not allowed", url=url), 400
    try:
        # VULN: redirects followed without re-applying the blocklist.
        resp = requests.get(url, timeout=4, allow_redirects=True)
        body = resp.text[:3000]
        return render_template_string(HOME, fetched=f"[{resp.status_code}] {body}", error=None, url=url)
    except Exception as e:
        return render_template_string(HOME, fetched=None, error=f"Fetch error: {e}", url=url), 500


@app.route("/jump", methods=["GET"])
def jump():
    to = request.args.get("to", "")
    if not (to.startswith("http://") or to.startswith("https://")):
        return "Relay target must be http(s)", 400
    return redirect(to, code=302)


@app.route("/health")
def health():
    return "ok"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
