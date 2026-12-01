import os, traceback
from flask import Flask, request, render_template_string, redirect

app = Flask(__name__)
FLAG = open("/app/flag.txt").read().strip() if os.path.exists("/app/flag.txt") else "OWL{dummy07}"
# hidden endpoint and hinted config — only visible via debug dump
HIDDEN_PATH = "/_owl-internal-9f3a2/console"
DEBUG_INFO = {
    "APP_ROOT": "/app",
    "HIDDEN_ENDPOINT": HIDDEN_PATH,
    "ENV": "development",
    "DEBUG": True,
    "DB": "sqlite:////app/data.db",
    "NOTE": "internal console moved here for ops debugging"
}

NOTES = {
    1: "Welcome to Owl Notes — your secure notebook.",
    2: "Remember: error messages are your friends (for developers).",
    3: "TODO: remove debug route before production."
}

HOME = """<!doctype html><html><head><meta charset="utf-8"><title>Owl Notes</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}body{font-family:Inter,system-ui,sans-serif;background:#0b0e14;color:#e6e6e6;min-height:100vh}
nav{display:flex;justify-content:space-between;align-items:center;padding:18px 40px;background:#12151d;border-bottom:1px solid #1e232e}
.hero{max-width:780px;margin:40px auto;padding:0 20px}
.card{background:#12151d;border:1px solid #1e232e;border-radius:14px;padding:24px;margin-top:20px}
a{color:#8ab4f8;text-decoration:none}
input{padding:10px;border-radius:8px;border:1px solid #2a3347;background:#0b0e14;color:#fff;width:160px}
button{padding:10px 18px;border-radius:8px;border:none;background:#8ab4f8;color:#0b0e14;font-weight:700;cursor:pointer}
pre{background:#0b0e14;border:1px solid #2a3347;padding:14px;border-radius:8px;overflow:auto;font-size:12px;color:#9aa0a6}
</style></head><body>
<nav><b>🦉 OWL Notes</b><span style="color:#5f6368;font-size:13px">Internal notebook — v1.2.0</span></nav>
<div class="hero">
<div class="card">
<h2>Your Notes</h2>
<p style="color:#9aa0a6;margin-top:8px">View a note by ID.</p>
<form method="GET" action="/note" style="margin-top:16px;display:flex;gap:8px">
<input name="id" placeholder="note id (1-3)" value="1">
<button>View</button>
</form>
<p style="color:#5f6368;font-size:12px;margin-top:10px">Tip: valid IDs are 1 and 2.</p>
</div>
<div class="card">
<h3>About</h3>
<p style="color:#9aa0a6;margin-top:8px">Production build. Error handling hardened. No debug info is shown to users — or so we hope.</p>
</div>
</div>
</body></html>"""

NOTE_HTML = """<!doctype html><html><head><meta charset="utf-8"><title>Note {{nid}}</title>
<style>body{font-family:system-ui;background:#0b0e14;color:#e6e6e6;padding:40px}
.card{background:#12151d;border:1px solid #1e232e;border-radius:12px;padding:24px;max-width:700px}
a{color:#8ab4f8}</style></head><body>
<div class="card"><h2>Note #{{nid}}</h2><p style="color:#9aa0a6;margin-top:12px">{{content}}</p>
<a href="/">← Back</a></div>
</body></html>"""

@app.route("/")
def home():
    return HOME

@app.route("/note")
def note():
    raw = request.args.get("id", "1")
    try:
        # ponytail: int() without validation → ValueError leaks debug page
        nid = int(raw)
        if nid not in NOTES:
            return render_template_string(NOTE_HTML, nid=nid, content="Note not found."), 404
        return render_template_string(NOTE_HTML, nid=nid, content=NOTES[nid])
    except Exception as e:
        # Intentionally verbose debug output (Easy vuln) — exposes HIDDEN_PATH
        tb = traceback.format_exc()
        src = ""
        try:
            src = open(__file__).read()[:1200]
        except: pass
        debug_html = f"""<!doctype html><html><head><meta charset="utf-8"><title>500 Internal Server Error</title>
<style>body{{font-family:ui-monospace,monospace;background:#0b0e14;color:#e6e6e6;padding:30px}}
.card{{background:#12151d;border:1px solid:#3a2a2a;border-radius:10px;padding:20px;max-width:900px}}
.warn{{background:#2a1a1a;border:1px solid:#5a2d2d;color:#ff8f8f;padding:12px;border-radius:8px;margin-bottom:16px}}
pre{{background:#0b0e14;border:1px solid #2a3347;padding:14px;border-radius:8px;overflow:auto;color:#9aa0a6;font-size:12px;white-space:pre-wrap}}
code{{color:#7CFC00}}</style></head><body>
<div class="card">
<div class="warn"><b>⚠ Debug Mode Enabled</b> — An unhandled exception occurred. Stack trace below (development mode).</div>
<h3>Traceback (most recent call last):</h3>
<pre>{tb}</pre>
<h3 style="margin-top:16px">Application Config</h3>
<pre>APP_ROOT = {DEBUG_INFO['APP_ROOT']}
ENV = {DEBUG_INFO['ENV']}
DEBUG = {DEBUG_INFO['DEBUG']}
HIDDEN_ENDPOINT = {DEBUG_INFO['HIDDEN_ENDPOINT']}
DB = {DEBUG_INFO['DB']}
NOTE = {DEBUG_INFO['NOTE']}</pre>
<h3 style="margin-top:16px">Source snippet (app.py)</h3>
<pre>{src}</pre>
<p style="color:#5f6368;font-size:12px;margin-top:12px">Set <code>DEBUG=False</code> before deploying to production.</p>
</div>
</body></html>"""
        return debug_html, 500

@app.route("/_owl-internal-9f3a2/console")
def hidden_console():
    # Only this endpoint returns flag — discovered via debug dump
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Ops Console</title>
<style>body{{font-family:system-ui;background:#0b0e14;color:#e6e6e6;padding:40px}}
.card{{background:#12151d;border:1px solid #1e232e;border-radius:12px;padding:24px;max-width:700px}}
.flag{{background:#1a2a1a;border:1px solid #2d5a2d;padding:16px;border-radius:8px;font-family:monospace;color:#7CFC00;margin-top:16px}}</style></head><body>
<div class="card"><h2>🔧 OWL Internal Console</h2><p style="color:#9aa0a6">Access granted — debug endpoint. Flag below.</p>
<div class="flag">{FLAG}</div>
</div></body></html>"""

@app.route("/health")
def health():
    return "ok"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
