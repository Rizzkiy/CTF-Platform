import os
from flask import Flask, request, render_template_string

app = Flask(__name__)
FLAG = open("/app/flag.txt").read().strip() if os.path.exists("/app/flag.txt") else "OWL{dummy09}"
app.config["FLAG"] = FLAG
app.config["SECRET_KEY"] = "owl-secret-key-not-the-flag"

HOME = """<!doctype html><html><head><meta charset="utf-8"><title>Owl Greeting</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}body{font-family:Inter,system-ui,sans-serif;background:#0b0e14;color:#e6e6e6;min-height:100vh}
nav{display:flex;justify-content:space-between;align-items:center;padding:18px 40px;background:#12151d;border-bottom:1px solid #1e232e}
.hero{max-width:700px;margin:40px auto;padding:0 20px}
.card{background:#12151d;border:1px solid #1e232e;border-radius:14px;padding:28px;margin-top:20px}
input{width:100%;padding:12px;border-radius:8px;border:1px solid #2a3347;background:#0b0e14;color:#fff;margin-top:12px}
button{padding:12px 20px;border-radius:8px;border:none;background:#8ab4f8;color:#0b0e14;font-weight:700;cursor:pointer;margin-top:12px}
.greet{margin-top:18px;padding:16px;background:#0b0e14;border:1px solid #2a3347;border-radius:8px}
a{color:#8ab4f8}
.hint{color:#5f6368;font-size:12px;margin-top:10px}
</style></head><body>
<nav><b>🦉 OWL Greeting Card</b><span style="color:#5f6368;font-size:13px">Personalized greeting</span></nav>
<div class="hero">
<div class="card">
<h2>Create your greeting</h2>
<p style="color:#9aa0a6;margin-top:8px">Enter your name and we will create a personalized greeting card for you.</p>
<form method="POST" action="/greet">
<input name="name" placeholder="Your name, e.g. Riku" required maxlength="200">
<button>Create Card</button>
</form>
<p class="hint">We use server-side templates to render your greeting.</p>
</div>
{% if greeting is defined %}
<div class="card">
<h3>Your Greeting</h3>
<div class="greet">{{greeting|safe}}</div>
</div>
{% endif %}
</div>
</body></html>"""

# ponytail: greeting uses render_template_string on user-controlled string — classic SSTI, kept simple for Medium
@app.route("/", methods=["GET"])
def index():
    return render_template_string(HOME)

@app.route("/greet", methods=["POST"])
def greet():
    name = request.form.get("name", "guest")[:200]
    # intentionally vulnerable: user input interpolated into template string
    template = f"Hello, {name}! Welcome to the OWL Greeting Service. Have a nice day!"
    # render_template_string will evaluate Jinja2 expressions inside name
    rendered = render_template_string(template)
    # wrap in outer page
    return render_template_string(HOME, greeting=rendered)

@app.route("/health")
def health():
    return "ok"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
