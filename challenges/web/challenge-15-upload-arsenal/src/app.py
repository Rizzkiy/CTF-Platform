import os
import subprocess
from flask import Flask, request, send_from_directory, render_template_string

app = Flask(__name__)
UPLOAD_FOLDER = "/app/uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

ALLOWED_EXT = (".png", ".jpg", ".jpeg", ".gif")
MAX_SIZE = 2 * 1024 * 1024

HTML = """<!doctype html><html><head><meta charset="utf-8"><title>Owl Arsenal — Avatar Service</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}body{font-family:Inter,system-ui,sans-serif;background:#0b0e14;color:#e6e6e6;min-height:100vh}
nav{display:flex;justify-content:space-between;align-items:center;padding:18px 40px;background:#12151d;border-bottom:1px solid #1e232e}
.hero{max-width:800px;margin:40px auto;padding:0 20px}
.card{background:#12151d;border:1px solid #1e232e;border-radius:14px;padding:28px;margin-top:20px}
input[type=file]{width:100%;padding:14px;background:#0b0e14;border:1px dashed #2a3347;border-radius:10px;color:#9aa0a6;margin:12px 0}
button{background:#8ab4f8;color:#0b0e14;border:none;padding:12px 22px;border-radius:8px;font-weight:700;cursor:pointer}
.hint{color:#5f6368;font-size:12px;margin-top:10px}
a{color:#8ab4f8}
.out{margin-top:14px;padding:12px;background:#0b0e14;border:1px solid #2a3347;border-radius:8px;font-family:monospace;font-size:13px;white-space:pre-wrap}
.err{margin-top:16px;padding:12px;border-radius:8px;background:#2a1a1a;border:1px solid #5a2d2d;color:#ff6b6b}
.ok{margin-top:16px;padding:12px;border-radius:8px;background:#1a2a1a;border:1px solid #2d5a2d;color:#7CFC00}
</style></head><body>
<nav><b>🦉 OWL Arsenal — Hardened Avatar Service</b><span style="color:#5f6368;font-size:13px">v2.0 — now with 3 validation layers</span></nav>
<div class="hero">
<div class="card">
<h2>Upload Avatar</h2>
<p style="color:#9aa0a6;margin-top:6px">Max 2MB. PNG, JPG, GIF only. We verify extension, Content-Type <i>and</i> file magic bytes. Original filenames are kept so you can find your file.</p>
<form method="POST" action="/upload" enctype="multipart/form-data" style="margin-top:16px">
<input type="file" name="file" accept="image/*" required>
<button type="submit">Upload</button>
</form>
<p class="hint">After upload we checksum your file for integrity. Served from <code>/uploads/&lt;filename&gt;</code>.</p>
{% if msg %}<div class="ok">{{msg|safe}}</div>{% endif %}
{% if error %}<div class="err">{{error}}</div>{% endif %}
{% if checksum %}<div class="out">checksum: {{checksum}}</div>{% endif %}
</div>
</div>
</body></html>"""

MAGIC = {
    ".png": [b"\x89PNG\r\n\x1a\n"],
    ".jpg": [b"\xff\xd8\xff"],
    ".jpeg": [b"\xff\xd8\xff"],
    ".gif": [b"GIF87a", b"GIF89a"],
}


@app.route("/")
def index():
    return render_template_string(HTML)


@app.route("/upload", methods=["POST"])
def upload():
    if "file" not in request.files:
        return render_template_string(HTML, error="No file part"), 400
    f = request.files["file"]
    if not f.filename:
        return render_template_string(HTML, error="No selected file"), 400
    # Layer 1: extension allowlist
    filename = os.path.basename(f.filename)
    if not filename:
        return render_template_string(HTML, error="Invalid filename"), 400
    ext = os.path.splitext(filename)[1].lower()
    if ext not in ALLOWED_EXT:
        return render_template_string(HTML, error=f"Extension '{ext}' not allowed. Use PNG, JPG, GIF."), 400
    # Layer 2: MIME check
    ctype = f.content_type or ""
    if not ctype.startswith("image/"):
        return render_template_string(HTML, error=f"Only image files allowed. Your Content-Type is '{ctype}'"), 400
    data = f.read()
    if len(data) > MAX_SIZE:
        return render_template_string(HTML, error="File too large"), 400
    # Layer 3: magic-byte check
    signatures = MAGIC.get(ext, [])
    if not any(data.startswith(s) for s in signatures):
        return render_template_string(HTML, error="File content does not match its extension (magic bytes mismatch)"), 400
    path = os.path.join(UPLOAD_FOLDER, filename)
    with open(path, "wb") as fh:
        fh.write(data)
    # ponytail: integrity checksum via shell — filename flows into shell unquoted.
    # Intended vuln: command injection via crafted filename (real image bytes still required).
    try:
        out = subprocess.check_output(f"md5sum {path}", shell=True, stderr=subprocess.STDOUT, timeout=5).decode(errors="ignore").strip()
    except subprocess.CalledProcessError as e:
        out = e.output.decode(errors="ignore").strip()
    link = f"/uploads/{filename}"
    msg = f'File uploaded: <a href="{link}">{filename}</a>'
    return render_template_string(HTML, msg=msg, checksum=out)


@app.route("/uploads/<path:filename>")
def serve_file(filename):
    safe = os.path.basename(filename)
    return send_from_directory(UPLOAD_FOLDER, safe)


@app.route("/health")
def health():
    return "ok"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
