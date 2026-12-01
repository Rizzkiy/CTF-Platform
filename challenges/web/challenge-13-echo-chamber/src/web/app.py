import html
import os
from flask import Flask, request, redirect, render_template_string

app = Flask(__name__)
FLAG_PATH = "/app/flag.txt"
FLAG = open(FLAG_PATH).read().strip() if os.path.exists(FLAG_PATH) else "OWL{dummy13}"
NOTES = [
    {"user": "moderator", "msg": "Welcome to Owl Board! Be nice."},
]
REPORTS = []

PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>Owl Board</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}body{font-family:Inter,system-ui,sans-serif;background:#0b0e14;color:#e6e6e6;min-height:100vh}
nav{display:flex;justify-content:space-between;align-items:center;padding:18px 40px;background:#12151d;border-bottom:1px solid #1e232e}
.hero{max-width:800px;margin:40px auto;padding:0 20px}
.card{background:#12151d;border:1px solid #1e232e;border-radius:14px;padding:24px;margin-top:20px}
input,textarea{width:100%;padding:12px;border-radius:8px;border:1px solid #2a3347;background:#0b0e14;color:#fff;margin-top:10px}
button{padding:12px 20px;border-radius:8px;border:none;background:#8ab4f8;color:#0b0e14;font-weight:700;cursor:pointer;margin-top:12px}
.note{border:1px solid #2a3347;border-radius:10px;padding:14px;margin-top:12px;background:#0b0e14}
.note b{color:#8ab4f8}.hint{color:#5f6368;font-size:12px;margin-top:10px}
a{color:#8ab4f8}
</style></head><body>
<nav><b>🦉 OWL Board — Feedback</b><span style="color:#5f6368;font-size:13px">Moderator reviews every post</span></nav>
<div class="hero">
<div class="card">
<h2>Leave feedback</h2>
<form method="POST" action="/post">
<input name="user" placeholder="your name" maxlength="40" required>
<textarea name="msg" placeholder="your message" rows="3" maxlength="2000" required></textarea>
<button>Post</button>
</form>
<p class="hint">Basic HTML is allowed: <code>&lt;b&gt; &lt;i&gt; &lt;u&gt; &lt;a&gt;</code>. Everything else is filtered. A moderator reads every new post shortly after it is submitted.</p>
</div>
<div class="card">
<h2>Recent posts</h2>
%%NOTES%%
</div>
</div>
</body></html>"""

ALLOWED = ("b", "i", "u", "a")


def sanitize(s):
    # ponytail: naive tag filter — strips <script> literally but keeps
    # event-handler attributes and other tags. Intended vuln: stored XSS
    # via e.g. <img onerror=...> or <svg onload=...> viewed by admin bot.
    s = s.replace("<script", "&lt;script").replace("</script", "&lt;/script")
    return s


@app.route("/")
def index():
    cards = ""
    for n in reversed(NOTES[-30:]):
        cards += f'<div class="note"><b>{html.escape(n["user"])}</b><div>{sanitize(n["msg"])}</div></div>\n'
    return render_template_string(PAGE.replace("%%NOTES%%", cards))


@app.route("/post", methods=["POST"])
def post():
    user = (request.form.get("user", "") or "")[:40]
    msg = (request.form.get("msg", "") or "")[:2000]
    if not user.strip() or not msg.strip():
        return "name and message required", 400
    NOTES.append({"user": user.strip(), "msg": msg.strip()})
    return redirect("/")


@app.route("/admin/flag")
def admin_flag():
    # Only the admin bot (secret token) may read the flag page.
    # The bot visits this page with the token; participants must steal it
    # via stored XSS running in the bot's browser context.
    if request.cookies.get("admin_token") != open("/app/admin_token.txt").read().strip():
        return "Forbidden", 403
    return render_template_string(
        "<!doctype html><html><body><h1>Moderator console</h1>"
        "<p>Your secret: {{flag}}</p></body></html>", flag=FLAG)


@app.route("/report", methods=["GET", "POST"])
def report():
    # Exfil sink: stores whatever the admin-context JS sends.
    # Participants poll GET /report to retrieve the flag stolen by their XSS.
    if request.method == "POST":
        data = request.values.get("flag", "") or request.values.get("c", "") or request.data.decode(errors="ignore")[:2000]
        if data:
            REPORTS.append(data[:500])
            REPORTS[:] = REPORTS[-30:]
        return "ok"
    cards = "".join(f'<div class="note"><b>report</b><div>{html.escape(r)}</div></div>\n' for r in REPORTS[-30:])
    return render_template_string(
        "<!doctype html><html><head><meta charset='utf-8'><title>Reports</title></head>"
        "<body><h1>Exfil reports</h1>" + cards + "</body></html>")


@app.route("/health")
def health():
    return "ok"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
