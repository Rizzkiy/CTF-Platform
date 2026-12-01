from flask import Flask, send_from_directory, Response

app = Flask(__name__)
FLAG = open("/app/flag.txt").read().strip() if __import__("os").path.exists("/app/flag.txt") else "OWL{dummy_flag_hidden}"

@app.route("/")
def home():
    return """<!doctype html>
<html><head><meta charset="utf-8"><title>Owl Corp - Home</title>
<style>
*{margin:0;padding:0;box-sizing:border-box}
body{font-family:Inter,system-ui,sans-serif;background:#0f1115;color:#e6e6e6}
nav{display:flex;justify-content:space-between;align-items:center;padding:20px 40px;background:#151821;border-bottom:1px solid #222}
nav a{color:#8ab4f8;text-decoration:none;margin-left:20px}
.hero{padding:80px 40px;max-width:900px}
.hero h1{font-size:42px;margin-bottom:12px}
.hero p{color:#9aa0a6;line-height:1.6}
.card{background:#151821;border:1px solid #232733;border-radius:12px;padding:24px;margin-top:24px}
footer{padding:20px 40px;color:#5f6368;font-size:12px;border-top:1px solid #222;margin-top:60px}
</style></head>
<body>
<nav><div><b>🦉 OWL CORP</b></div><div><a href="/">Home</a><a href="/about">About</a><a href="/contact">Contact</a></div></nav>
<div class="hero">
<h1>Welcome to Owl Corp</h1>
<p>We build secure infrastructure for the future. Trusted by thousands. Our platform is hardened, audited, and ready for scale.</p>
<div class="card">
<h3>About Us</h3>
<p style="color:#9aa0a6;margin-top:8px">Owl Corp is a fictional tech company. We love owls. Our security team works 24/7 to keep things safe. Nothing to see here.</p>
</div>
<div class="card">
<h3>Latest News</h3>
<p style="color:#9aa0a6;margin-top:8px">2024-03-15 — We launched our new dashboard.<br>2024-02-01 — Security audit passed with flying colors.</p>
</div>
</div>
<footer>© 2024 Owl Corp — All rights reserved.</footer>
</body></html>"""

@app.route("/about")
def about():
    return """<!doctype html><html><head><meta charset="utf-8"><title>About - Owl Corp</title>
<style>body{font-family:system-ui;background:#0f1115;color:#e6e6e6;padding:40px}</style></head>
<body><h1>About Owl Corp</h1><p>We are owls. We like night. We like security.</p><a href="/" style="color:#8ab4f8">← Back</a></body></html>"""

@app.route("/contact")
def contact():
    return """<!doctype html><html><head><meta charset="utf-8"><title>Contact</title>
<style>body{font-family:system-ui;background:#0f1115;color:#e6e6e6;padding:40px}</style></head>
<body><h1>Contact</h1><p>support@owlcorp.local</p><a href="/" style="color:#8ab4f8">← Back</a></body></html>"""

@app.route("/robots.txt")
def robots():
    return Response("User-agent: *\nDisallow: /internal-archive-2024\n", mimetype="text/plain")

@app.route("/internal-archive-2024")
def hidden():
    return f"""<!doctype html><html><head><meta charset="utf-8"><title>Archive</title>
<style>body{{font-family:system-ui;background:#0f1115;color:#e6e6e6;padding:40px}} .flag{{background:#1a2a1a;border:1px solid #2d5a2d;padding:20px;border-radius:10px;margin-top:20px;font-family:monospace;color:#7CFC00}}</style></head>
<body><h1>🔒 Internal Archive 2024</h1><p>You found the hidden endpoint! Good recon.</p><div class="flag">{FLAG}</div></body></html>"""

@app.route("/sitemap.xml")
def sitemap():
    return Response('<?xml version="1.0"?><urlset><url><loc>/</loc></url><url><loc>/about</loc></url></urlset>', mimetype='application/xml')

if __name__=="__main__":
    app.run(host="0.0.0.0", port=5000)
