from flask import Flask, request, redirect, make_response, render_template_string

app = Flask(__name__)
FLAG = open("/app/flag.txt").read().strip() if __import__("os").path.exists("/app/flag.txt") else "OWL{dummy2}"

LOGIN_HTML = """<!doctype html><html><head><meta charset="utf-8"><title>Owl Portal</title>
<style>
*{box-sizing:border-box}body{font-family:system-ui;background:#0f1115;color:#e6e6e6;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0}
.card{background:#151821;border:1px solid #232733;border-radius:16px;padding:32px;width:360px}
input{width:100%;padding:10px;margin:8px 0;border-radius:8px;border:1px solid #333;background:#0f1115;color:#fff}
button{width:100%;padding:10px;background:#8ab4f8;border:none;border-radius:8px;font-weight:700;cursor:pointer;margin-top:10px}
a{color:#8ab4f8}
</style></head><body>
<div class="card"><h2>🦉 Owl Portal</h2><p style="color:#9aa0a6;font-size:13px">Login as guest to continue.</p>
<form method="POST" action="/login">
<input name="username" placeholder="Username" required>
<input name="password" type="password" placeholder="Password" required>
<button>Login</button>
</form>
<p style="font-size:12px;color:#5f6368;margin-top:12px">Hint: guest / guest</p></div></body></html>"""

DASH = """<!doctype html><html><head><meta charset="utf-8"><title>Dashboard</title>
<style>body{font-family:system-ui;background:#0f1115;color:#e6e6e6;padding:40px}
nav{display:flex;justify-content:space-between;background:#151821;padding:16px 24px;border-radius:12px;border:1px solid #232733}
.badge{padding:4px 10px;border-radius:99px;font-size:12px;background:#1a2a1a;color:#7CFC00;border:1px solid #2d5a2d}
.card{background:#151821;border:1px solid #232733;border-radius:12px;padding:24px;margin-top:24px}
</style></head><body>
<nav><b>🦉 Owl Portal</b><div><span class="badge">role: {{role}}</span> <a href="/logout" style="color:#8ab4f8;margin-left:12px">Logout</a></div></nav>
<div class="card"><h2>Welcome, {{user}}!</h2><p style="color:#9aa0a6">You are logged in as <b>{{role}}</b>.</p>
{% if role=='admin' %}
<div style="background:#1a2a1a;border:1px solid #2d5a2d;padding:16px;border-radius:10px;margin-top:16px;font-family:monospace;color:#7CFC00">{{flag}}</div>
<p style="color:#7CFC00;margin-top:10px">Admin access granted.</p>
{% else %}
<p style="color:#9aa0a6;margin-top:16px">Regular user dashboard. Admin panel at <code>/admin</code> — access denied for your role.</p>
{% endif %}
</div>
<div class="card"><h3>Profile</h3><p style="color:#9aa0a6">Username: {{user}}<br>Role: {{role}}</p></div>
</body></html>"""

ADMIN_HTML = """<!doctype html><html><head><meta charset="utf-8"><title>Admin</title>
<style>body{font-family:system-ui;background:#0f1115;color:#e6e6e6;padding:40px}
.card{background:#151821;border:1px solid #232733;border-radius:12px;padding:24px}</style></head><body>
<div class="card"><h2>Admin Panel</h2>
{% if role=='admin' %}
<p style="color:#7CFC00">Welcome admin!</p><div style="background:#1a2a1a;border:1px solid #2d5a2d;padding:16px;border-radius:10px;font-family:monospace;color:#7CFC00">{{flag}}</div>
{% else %}
<p style="color:#ff6b6b">Access Denied. Your role is '{{role}}'. Admin only.</p>
{% endif %}
<a href="/dashboard" style="color:#8ab4f8">← Dashboard</a></div></body></html>"""

@app.route("/")
def index():
    if request.cookies.get("session"):
        return redirect("/dashboard")
    return LOGIN_HTML

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="GET":
        return LOGIN_HTML
    u=request.form.get("username","")
    p=request.form.get("password","")
    # simple check: guest/guest or admin/admin123 (but admin not needed)
    if (u=="guest" and p=="guest") or (u=="admin" and p=="admin123"):
        role="admin" if u=="admin" else "user"
        resp=make_response(redirect("/dashboard"))
        resp.set_cookie("session", u, httponly=False)
        resp.set_cookie("role", role, httponly=False)
        return resp
    return "Invalid credentials. Try guest/guest", 401

@app.route("/dashboard")
def dashboard():
    user=request.cookies.get("session")
    role=request.cookies.get("role","user")
    if not user:
        return redirect("/")
    return render_template_string(DASH, user=user, role=role, flag=FLAG)

@app.route("/admin")
def admin():
    user=request.cookies.get("session")
    role=request.cookies.get("role","user")
    if not user:
        return redirect("/")
    return render_template_string(ADMIN_HTML, role=role, flag=FLAG)

@app.route("/logout")
def logout():
    resp=make_response(redirect("/"))
    resp.delete_cookie("session"); resp.delete_cookie("role")
    return resp

if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000)
