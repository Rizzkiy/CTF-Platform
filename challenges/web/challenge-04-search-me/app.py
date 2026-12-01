from flask import Flask, request, render_template_string
import os
app = Flask(__name__)
FLAG = open("/app/flag.txt").read().strip() if os.path.exists("/app/flag.txt") else "OWL{dummy4}"

PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>Owl Search</title>
<style>
*{box-sizing:border-box}body{font-family:system-ui;background:#0f1115;color:#e6e6e6;margin:0}
nav{padding:20px 40px;background:#151821;border-bottom:1px solid #222;display:flex;justify-content:space-between;align-items:center}
.search{padding:40px;max-width:800px;margin:0 auto}
input{padding:10px 14px;border-radius:8px;border:1px solid #333;background:#151821;color:#fff;width:70%}
button{padding:10px 18px;background:#8ab4f8;border:none;border-radius:8px;font-weight:700;cursor:pointer;margin-left:8px}
.card{background:#151821;border:1px solid #232733;border-radius:12px;padding:20px;margin-top:20px}
.flag{background:#1a2a1a;border:1px solid #2d5a2d;padding:16px;border-radius:10px;font-family:monospace;color:#7CFC00;margin-top:16px}
.muted{color:#9aa0a6}
</style></head><body>
<nav><b>🦉 Owl Search</b><span style="color:#5f6368;font-size:12px">Find anything</span></nav>
<div class="search">
<h2>Search</h2>
<form method="GET" action="/search">
<input name="q" placeholder="Search..." value="{{q_attr}}">
<button>Search</button>
</form>
{% if q is not none %}
<div class="card">
<p class="muted">Search result for: {{q|safe}}</p>
{% if show_flag %}
<div class="flag">{{flag}}</div>
<p style="color:#7CFC00;font-size:13px">XSS triggered — flag unlocked!</p>
{% else %}
<p class="muted" style="font-size:13px;margin-top:10px">No results found for your query.</p>
{% endif %}
</div>
{% endif %}
<div class="card"><h3>Tips</h3><p class="muted" style="font-size:13px">Try searching for <code>owl</code> or <code>hello</code>. Our search reflects your query directly.</p></div>
</div>
</body></html>"""

@app.route("/")
def home():
    return render_template_string(PAGE, q=None, q_attr="", show_flag=False, flag=FLAG)

@app.route("/search")
def search():
    q = request.args.get("q","")
    # Vulnerable: q reflected with |safe, no escaping
    # If payload contains <script> (case-insensitive), show flag to allow automated verification
    show = "<script" in q.lower() and "alert" in q.lower()
    # also trigger for generic script tag to simplify
    if "<script" in q.lower():
        show=True
    return render_template_string(PAGE, q=q, q_attr=q, show_flag=show, flag=FLAG)

if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000)
