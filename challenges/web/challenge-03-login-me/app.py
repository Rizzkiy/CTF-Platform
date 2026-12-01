import sqlite3, os
from flask import Flask, request, render_template_string, redirect, g

app = Flask(__name__)
FLAG = open("/app/flag.txt").read().strip() if os.path.exists("/app/flag.txt") else "OWL{dummy3}"
DB = "/tmp/app.db"

def init_db():
    need = not os.path.exists(DB)
    con = sqlite3.connect(DB)
    cur = con.cursor()
    cur.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, username TEXT, password TEXT, role TEXT)")
    cur.execute("DELETE FROM users")
    cur.execute("INSERT INTO users (username,password,role) VALUES ('admin','S3cur3P@ssw0rd!','admin')")
    cur.execute("INSERT INTO users (username,password,role) VALUES ('guest','guest','user')")
    cur.execute("INSERT INTO users (username,password,role) VALUES ('owl','hoot123','user')")
    con.commit(); con.close()

init_db()

TEMPLATE = """<!doctype html><html><head><meta charset="utf-8"><title>Owl Login</title>
<style>
*{box-sizing:border-box}body{font-family:system-ui;background:#0f1115;color:#e6e6e6;display:flex;align-items:center;justify-content:center;min-height:100vh;margin:0}
.card{background:#151821;border:1px solid #232733;border-radius:16px;padding:32px;width:380px}
input{width:100%;padding:10px;margin:8px 0;border-radius:8px;border:1px solid #333;background:#0f1115;color:#fff}
button{width:100%;padding:10px;background:#8ab4f8;border:none;border-radius:8px;font-weight:700;cursor:pointer;margin-top:10px}
.msg{padding:10px;border-radius:8px;margin-top:12px;font-size:13px}
.err{background:#2a1515;border:1px solid #5a2d2d;color:#ff8a80}
.ok{background:#1a2a1a;border:1px solid #2d5a2d;color:#7CFC00;font-family:monospace}
</style></head><body>
<div class="card"><h2>🦉 Owl Secure Login</h2><p style="color:#9aa0a6;font-size:13px">Sign in to access your account.</p>
<form method="POST">
<input name="username" placeholder="Username" required>
<input name="password" type="password" placeholder="Password" required>
<button>Login</button>
</form>
{% if msg %}<div class="msg {{cls}}">{{msg|safe}}</div>{% endif %}
<p style="font-size:11px;color:#5f6368;margin-top:12px">Demo account: guest / guest</p>
</div></body></html>"""

SUCCESS = """<!doctype html><html><head><meta charset="utf-8"><title>Welcome</title>
<style>body{font-family:system-ui;background:#0f1115;color:#e6e6e6;padding:40px}
.card{background:#151821;border:1px solid #232733;border-radius:12px;padding:24px;max-width:600px}
.flag{background:#1a2a1a;border:1px solid #2d5a2d;padding:16px;border-radius:10px;font-family:monospace;color:#7CFC00;margin-top:16px}
</style></head><body>
<div class="card"><h2>Welcome, {{user}}!</h2><p>Role: <b>{{role}}</b></p>
{% if role=='admin' %}
<div class="flag">{{flag}}</div>
<p style="color:#7CFC00">Admin authentication successful!</p>
{% else %}
<p style="color:#9aa0a6">You are logged in as regular user. No flag here.</p>
{% endif %}
<a href="/" style="color:#8ab4f8">← Back</a></div></body></html>"""

@app.route("/", methods=["GET","POST"])
def login():
    msg=""; cls="err"
    if request.method=="POST":
        u=request.form.get("username","")
        p=request.form.get("password","")
        # Intentionally vulnerable query (string interpolation)
        query = f"SELECT username, role FROM users WHERE username='{u}' AND password='{p}'"
        try:
            con=sqlite3.connect(DB)
            cur=con.cursor()
            cur.execute(query)
            row=cur.fetchone()
            con.close()
            if row:
                user, role = row
                return render_template_string(SUCCESS, user=user, role=role, flag=FLAG)
            else:
                msg="Invalid credentials"
        except Exception as e:
            msg=f"SQL Error: {e}"
    return render_template_string(TEMPLATE, msg=msg, cls=cls)

if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000)
