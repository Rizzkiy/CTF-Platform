import os
import sqlite3
from flask import Flask, request, render_template_string, g

app = Flask(__name__)
DB = "/app/shop.db"
FLAG = open("/app/flag.txt").read().strip() if os.path.exists("/app/flag.txt") else "OWL{dummy14}"

PAGE = """<!doctype html><html><head><meta charset="utf-8"><title>Owl Shop</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}body{font-family:Inter,system-ui,sans-serif;background:#0b0e14;color:#e6e6e6;min-height:100vh}
nav{display:flex;justify-content:space-between;align-items:center;padding:18px 40px;background:#12151d;border-bottom:1px solid #1e232e}
.hero{max-width:800px;margin:40px auto;padding:0 20px}
.card{background:#12151d;border:1px solid #1e232e;border-radius:14px;padding:24px;margin-top:20px}
input,select{padding:12px;border-radius:8px;border:1px solid #2a3347;background:#0b0e14;color:#fff;margin-top:10px}
button{padding:12px 20px;border-radius:8px;border:none;background:#8ab4f8;color:#0b0e14;font-weight:700;cursor:pointer;margin-top:12px}
.item{border:1px solid #2a3347;border-radius:10px;padding:12px;margin-top:10px;background:#0b0e14}
.hint{color:#5f6368;font-size:12px;margin-top:10px}
a{color:#8ab4f8}.empty{color:#5f6368;margin-top:12px}
</style></head><body>
<nav><b>🦉 OWL Shop — Catalog</b><span style="color:#5f6368;font-size:13px">Filter by category</span></nav>
<div class="hero">
<div class="card">
<h2>Browse products</h2>
<form method="GET" action="/products">
<select name="category">
<option value="strings" %%S_strings%%>strings</option>
<option value="percussion" %%S_percussion%%>percussion</option>
<option value="keys" %%S_keys%%>keys</option>
</select>
<button>Filter</button>
</form>
<p class="hint">Categories: <code>strings</code>, <code>percussion</code>, <code>keys</code>.</p>
</div>
<div class="card">
<h2>Results for "{{cat}}"</h2>
%%ITEMS%%
</div>
</div>
</body></html>"""


def get_db():
    db = sqlite3.connect(DB)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    fresh = not os.path.exists(DB)
    db = get_db()
    if fresh:
        db.executescript("""
        CREATE TABLE products(id INTEGER PRIMARY KEY, name TEXT, category TEXT, price INT);
        INSERT INTO products(name, category, price) VALUES
          ('Owl Guitar','strings',299), ('Owl Violin','strings',499),
          ('Owl Drum','percussion',199), ('Owl Cymbal','percussion',99),
          ('Owl Piano','keys',999), ('Owl Synth','keys',599);
        CREATE TABLE secrets(id INTEGER PRIMARY KEY, k TEXT, v TEXT);
        """)
        db.execute("INSERT INTO secrets(k, v) VALUES ('flag', ?)", (FLAG,))
        db.commit()
    db.close()


@app.route("/")
def index():
    return render_template_string(PAGE.replace("%%S_strings%%", "selected").replace("%%S_percussion%%", "").replace("%%S_keys%%", "") .replace("%%ITEMS%%", '<p class="empty">Pick a category above.</p>'), cat="")


@app.route("/products")
def products():
    cat = request.args.get("category", "strings")
    sel = {c: ("selected" if c == cat[:20] else "") for c in ("strings", "percussion", "keys")}
    # ponytail: string-interpolated SQL; errors swallowed → generic empty page.
    # Intended vuln: boolean-based blind SQLi via result presence/absence.
    try:
        db = get_db()
        q = f"SELECT name, price FROM products WHERE category = '{cat}'"
        rows = db.execute(q).fetchall()
        db.close()
    except Exception:
        rows = []
    if rows:
        items = "".join(f'<div class="item"><b>{r["name"]}</b> — ${r["price"]}</div>' for r in rows)
    else:
        items = '<p class="empty">No products found.</p>'
    html = PAGE.replace("%%S_strings%%", sel["strings"]).replace("%%S_percussion%%", sel["percussion"]).replace("%%S_keys%%", sel["keys"]).replace("%%ITEMS%%", items)
    return render_template_string(html, cat=cat[:40])


@app.route("/health")
def health():
    return "ok"


init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
