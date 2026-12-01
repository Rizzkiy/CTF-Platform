from flask import Flask, request, redirect, make_response, render_template_string
import os
app = Flask(__name__)
FLAG = open("/app/flag.txt").read().strip() if os.path.exists("/app/flag.txt") else "OWL{dummy5}"

users = {
    1: {"id":1, "username":"guest", "email":"guest@owl.local", "bio":"Just a regular guest user.", "role":"user"},
    2: {"id":2, "username":"alice", "email":"alice@owl.local", "bio":"Security researcher. Loves owls.", "role":"user"},
    3: {"id":3, "username":"admin", "email":"admin@owl.local", "bio": FLAG, "role":"admin"},
}

LOGIN_HTML = """<!doctype html><html><head><meta charset="utf-8"><title>Owl Profile - Login</title>
<style>
*{box-sizing:border-box}body{font-family:system-ui;background:#0f1115;color:#e6e6e6;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0}
.card{background:#151821;border:1px solid #232733;border-radius:16px;padding:32px;width:360px}
input{width:100%;padding:10px;margin:8px 0;border-radius:8px;border:1px solid #333;background:#0f1115;color:#fff}
button{width:100%;padding:10px;background:#8ab4f8;border:none;border-radius:8px;font-weight:700;cursor:pointer;margin-top:10px}
</style></head><body>
<div class="card"><h2>🦉 Owl Profiles</h2><p style="color:#9aa0a6;font-size:13px">Login to view your profile.</p>
<form method="POST" action="/login">
<input name="username" placeholder="Username" required>
<input name="password" type="password" placeholder="Password" required>
<button>Login</button>
</form>
<p style="font-size:11px;color:#5f6368;margin-top:10px">Use guest / guest</p>
</div></body></html>"""

PROFILE_HTML = """<!doctype html><html><head><meta charset="utf-8"><title>Profile {{u.username}}</title>
<style>
body{font-family:system-ui;background:#0f1115;color:#e6e6e6;padding:40px}
nav{display:flex;justify-content:space-between;background:#151821;padding:16px 24px;border-radius:12px;border:1px solid #232733}
.card{background:#151821;border:1px solid #232733;border-radius:12px;padding:24px;margin-top:20px;max-width:600px}
.flag{background:#1a2a1a;border:1px solid #2d5a2d;padding:16px;border-radius:10px;font-family:monospace;color:#7CFC00;margin-top:12px}
.muted{color:#9aa0a6}
a{color:#8ab4f8}
</style></head><body>
<nav><b>🦉 Owl Profiles</b><div><a href="/profile?id={{my_id}}" style="margin-right:12px">My Profile</a><a href="/logout">Logout</a></div></nav>
<div class="card">
<h2>Profile #{{u.id}} — {{u.username}}</h2>
<p class="muted">Email: {{u.email}}</p>
<p class="muted">Role: {{u.role}}</p>
<p style="margin-top:12px">{{u.bio}}</p>
{% if u.id==3 %}
<div class="flag">{{u.bio}}</div>
{% endif %}
</div>
<div class="card"><p class="muted" style="font-size:13px">Try changing <code>?id=</code> parameter to view other profiles. IDOR?</p></div>
</body></html>"""

@app.route("/")
def index():
    if request.cookies.get("user"):
        return redirect("/profile?id=1")
    return LOGIN_HTML

@app.route("/login", methods=["POST"])
def login():
    u=request.form.get("username","")
    p=request.form.get("password","")
    if u=="guest" and p=="guest":
        resp=make_response(redirect("/profile?id=1"))
        resp.set_cookie("user","guest", httponly=False)
        return resp
    return "Invalid login. Use guest/guest",401

@app.route("/profile")
def profile():
    if not request.cookies.get("user"):
        return redirect("/")
    try:
        pid=int(request.args.get("id","1"))
    except:
        return "Invalid id",400
    u=users.get(pid)
    if not u:
        return "User not found",404
    # VULN: no authorization check, any id accessible
    return render_template_string(PROFILE_HTML, u=u, my_id=1)

@app.route("/logout")
def logout():
    resp=make_response(redirect("/"))
    resp.delete_cookie("user")
    return resp

if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000)
