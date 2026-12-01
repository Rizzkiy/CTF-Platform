import os
from flask import Flask, request, redirect, render_template_string, make_response, g

app = Flask(__name__)
FLAG = open("/app/flag.txt").read().strip() if os.path.exists("/app/flag.txt") else "OWL{dummy12}"

# Users: id -> {name, password}
USERS = {
    1: {"name": "guest", "password": "guest123"},
    2: {"name": "alice", "password": "alice123"},
    3: {"name": "vaultkeeper", "password": "v3ry_s3cret_k33per_pw"},
}
# Documents: doc_id -> {owner_id, title, body}
DOCS = {
    101: {"owner_id": 1, "title": "Guest shopping list", "body": "eggs, milk, bread"},
    102: {"owner_id": 2, "title": "Alice project notes", "body": "meeting at 10, deploy friday"},
    103: {"owner_id": 3, "title": "Vaultkeeper private memo", "body": "safe combo changed. flag: " + FLAG},
}

BASE = """<!doctype html><html><head><meta charset="utf-8"><title>Owl Vault</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}body{font-family:Inter,system-ui,sans-serif;background:#0b0e14;color:#e6e6e6;min-height:100vh}
nav{display:flex;justify-content:space-between;align-items:center;padding:18px 40px;background:#12151d;border-bottom:1px solid #1e232e}
.hero{max-width:800px;margin:40px auto;padding:0 20px}
.card{background:#12151d;border:1px solid #1e232e;border-radius:14px;padding:24px;margin-top:20px}
input{width:100%;padding:12px;border-radius:8px;border:1px solid #2a3347;background:#0b0e14;color:#fff;margin-top:10px}
button{padding:12px 20px;border-radius:8px;border:none;background:#8ab4f8;color:#0b0e14;font-weight:700;cursor:pointer;margin-top:12px}
a{color:#8ab4f8}.hint{color:#5f6368;font-size:12px;margin-top:10px}
pre{background:#0b0e14;border:1px solid #2a3347;padding:14px;border-radius:8px;overflow:auto;font-size:13px;color:#9aa0a6;white-space:pre-wrap;margin-top:12px}
.err{margin-top:14px;padding:12px;background:#2a1a1a;border:1px solid #5a2d2d;color:#ff6b6b;border-radius:8px}
</style></head><body>
<nav><b>🦉 OWL Vault — Documents</b><span style="color:#5f6368;font-size:13px">{{who}}</span></nav>
<div class="hero">
%%BODY%%
</div>
</body></html>"""

LOGIN = """<div class="card"><h2>Login</h2>
<p style="color:#9aa0a6;margin-top:6px">Login to access your documents. Try <code>guest / guest123</code>.</p>
<form method="POST" action="/login">
<input name="username" placeholder="username" required>
<input name="password" type="password" placeholder="password" required>
<button>Login</button></form>
%%ERR%%</div>"""


def current_user():
    uid = request.cookies.get("uid", "")
    try:
        uid = int(uid)
    except (TypeError, ValueError):
        return None
    return uid if uid in USERS else None


def page(body, who="not logged in"):
    return render_template_string(BASE.replace("%%BODY%%", body), who=who)


@app.route("/")
def index():
    uid = current_user()
    if uid is None:
        return page(LOGIN.replace("%%ERR%%", ""), "not logged in")
    u = USERS[uid]
    mine = [(d, v) for d, v in DOCS.items() if v["owner_id"] == uid]
    links = "".join(f'<li><a href="/users/{uid}/documents/{d}">{v["title"]}</a> (doc {d})</li>' for d, v in mine)
    body = f"""<div class="card"><h2>Hello, {u['name']}</h2>
<p style="color:#9aa0a6;margin-top:6px">Your user id is <code>{uid}</code>. Your documents:</p>
<ul style="margin-top:10px;color:#9aa0a6">{links or '<li>none</li>'}</ul>
<p class="hint">Other users: alice (id 2), vaultkeeper (id 3). Documents live at <code>/users/&lt;uid&gt;/documents/&lt;doc_id&gt;</code>.</p>
<p style="margin-top:10px"><a href="/logout">Logout</a></p></div>"""
    return page(body, u["name"])


@app.route("/login", methods=["POST"])
def login():
    username = request.form.get("username", "")
    password = request.form.get("password", "")
    for uid, u in USERS.items():
        if u["name"] == username and u["password"] == password:
            r = make_response(redirect("/"))
            r.set_cookie("uid", str(uid), httponly=False)
            return r
    return page(LOGIN.replace("%%ERR%%", '<div class="err">Invalid credentials</div>'), "not logged in"), 401


@app.route("/logout")
def logout():
    r = make_response(redirect("/"))
    r.delete_cookie("uid")
    return r


@app.route("/users/<int:uid>/documents/<int:doc_id>")
def get_doc(uid, doc_id):
    me = current_user()
    if me is None:
        return redirect("/")
    doc = DOCS.get(doc_id)
    if doc is None:
        return page('<div class="card"><div class="err">Document not found</div></div>', USERS[me]["name"]), 404
    # ponytail: checks uid in URL path matches session, but never checks
    # document ownership — doc_id is authoritative, uid param is cosmetic.
    # Intended vuln: /users/1/documents/103 bypasses the ownership check.
    if uid != me:
        return page('<div class="card"><div class="err">Forbidden: that is not your user path</div></div>', USERS[me]["name"]), 403
    body = f"""<div class="card"><h2>{doc['title']}</h2>
<p style="color:#5f6368;font-size:12px;margin-top:4px">doc {doc_id} · owner {doc['owner_id']}</p>
<pre>{doc['body']}</pre>
<p style="margin-top:10px"><a href="/">← back</a></p></div>"""
    return page(body, USERS[me]["name"])


@app.route("/health")
def health():
    return "ok"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
