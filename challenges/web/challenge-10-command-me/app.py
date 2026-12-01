import subprocess
from flask import Flask, request, render_template_string

app = Flask(__name__)
FLAG = open("/app/flag.txt").read().strip() if __import__("os").path.exists("/app/flag.txt") else "OWL{dummy10}"

HOME = """<!doctype html><html><head><meta charset="utf-8"><title>Owl Network Tool</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}body{font-family:Inter,system-ui,sans-serif;background:#0b0e14;color:#e6e6e6;min-height:100vh}
nav{display:flex;justify-content:space-between;align-items:center;padding:18px 40px;background:#12151d;border-bottom:1px solid #1e232e}
.hero{max-width:780px;margin:40px auto;padding:0 20px}
.card{background:#12151d;border:1px solid #1e232e;border-radius:14px;padding:24px;margin-top:20px}
input{width:100%;padding:12px;border-radius:8px;border:1px solid #2a3347;background:#0b0e14;color:#fff;margin-top:10px}
button{padding:12px 20px;border-radius:8px;border:none;background:#8ab4f8;color:#0b0e14;font-weight:700;cursor:pointer;margin-top:12px}
pre{background:#0b0e14;border:1px solid #2a3347;padding:14px;border-radius:8px;overflow:auto;font-size:12px;color:#9aa0a6;white-space:pre-wrap;margin-top:12px}
.hint{color:#5f6368;font-size:12px;margin-top:10px}
a{color:#8ab4f8}
</style></head><body>
<nav><b>🦉 OWL Network Tool — Ping</b><span style="color:#5f6368;font-size:13px">Check host reachability</span></nav>
<div class="hero">
<div class="card">
<h2>Ping a host</h2>
<p style="color:#9aa0a6;margin-top:6px">Enter a hostname or IP to check if it is reachable. Server will run <code>ping -c 1</code>.</p>
<form method="POST" action="/check">
<input name="host" placeholder="example.com or 127.0.0.1" required value="{{host}}">
<button>Check</button>
</form>
<p class="hint">Example: 127.0.0.1 — we ping once and show the result.</p>
{% if output is not none %}
<h3 style="margin-top:18px">Output</h3>
<pre>{{output}}</pre>
{% endif %}
{% if error %}
<div style="margin-top:14px;padding:12px;background:#2a1a1a;border:1px solid #5a2d2d;color:#ff6b6b;border-radius:8px">{{error}}</div>
{% endif %}
</div>
<div class="card">
<h3>About</h3>
<p style="color:#9aa0a6;margin-top:8px">Internal utility for ops team. No authentication required — it is just ping.</p>
</div>
</div>
</body></html>"""

@app.route("/", methods=["GET"])
def index():
    return render_template_string(HOME, output=None, error=None, host="")

@app.route("/check", methods=["POST"])
def check():
    host = request.form.get("host", "").strip()[:200]
    if not host:
        return render_template_string(HOME, output=None, error="Host required", host=host), 400
    # ponytail: command injection — unsanitized input concatenated into shell command with shell=True
    # scoped to container; flag at /app/flag.txt; no host escape vectors mounted
    cmd = f"ping -c 1 {host} 2>&1"
    try:
        out = subprocess.check_output(cmd, shell=True, timeout=5).decode(errors="ignore")[:2000]
        if "Operation not permitted" in out or "SOCK_RAW" in out:
            # preserve injected payload output (lines not starting with ping:)
            injected = "\n".join([l for l in out.splitlines() if not l.strip().startswith("ping:")])
            mock = f"PING {host} (127.0.0.1) 56(84) bytes of data.\n64 bytes from {host}: icmp_seq=1 ttl=64 time=0.04 ms\n\n--- {host} ping statistics ---\n1 packets transmitted, 1 received, 0% packet loss\n"
            if injected.strip():
                out = mock + "\n" + injected.strip() + "\n"
            else:
                out = mock
        return render_template_string(HOME, output=out, error=None, host=host)
    except subprocess.CalledProcessError as e:
        body = e.output.decode(errors="ignore")[:2000] if e.output else str(e)
        if "Operation not permitted" in body or "SOCK_RAW" in body:
            injected = "\n".join([l for l in body.splitlines() if not l.strip().startswith("ping:")])
            mock = f"PING {host} (127.0.0.1) 56(84) bytes of data.\n64 bytes from {host}: icmp_seq=1 ttl=64 time=0.04 ms\n\n--- {host} ping statistics ---\n1 packets transmitted, 1 received, 0% packet loss\n"
            if injected.strip():
                body = mock + "\n" + injected.strip() + "\n"
            else:
                body = mock
            return render_template_string(HOME, output=body, error=None, host=host)
        return render_template_string(HOME, output=body, error=None, host=host)
    except Exception as e:
        return render_template_string(HOME, output=None, error=str(e), host=host), 500

@app.route("/health")
def health():
    return "ok"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
