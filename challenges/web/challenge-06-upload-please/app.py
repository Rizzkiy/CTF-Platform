import os, subprocess
from flask import Flask, request, send_from_directory, Response, render_template_string

app = Flask(__name__)
UPLOAD_FOLDER = "/app/uploads"
FLAG_PATH = "/app/flag.txt"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
FLAG = open(FLAG_PATH).read().strip() if os.path.exists(FLAG_PATH) else "OWL{dummy}"

HTML = """<!doctype html><html><head><meta charset="utf-8"><title>Owl Upload</title>
<style>
*{box-sizing:border-box;margin:0;padding:0}body{font-family:Inter,system-ui,sans-serif;background:#0b0e14;color:#e6e6e6;min-height:100vh}
nav{display:flex;justify-content:space-between;align-items:center;padding:18px 40px;background:#12151d;border-bottom:1px solid #1e232e}
.hero{max-width:800px;margin:40px auto;padding:0 20px}
.card{background:#12151d;border:1px solid #1e232e;border-radius:14px;padding:28px;margin-top:20px}
input[type=file]{width:100%;padding:14px;background:#0b0e14;border:1px dashed #2a3347;border-radius:10px;color:#9aa0a6;margin:12px 0}
button{background:#8ab4f8;color:#0b0e14;border:none;padding:12px 22px;border-radius:8px;font-weight:700;cursor:pointer}
.hint{color:#5f6368;font-size:12px;margin-top:10px}
.preview img{max-width:220px;border-radius:10px;margin-top:12px;border:1px solid #2a3347}
a{color:#8ab4f8}
.uploaded{margin-top:14px;padding:12px;background:#0b0e14;border:1px solid #2a3347;border-radius:8px;font-family:monospace;font-size:13px}
</style></head><body>
<nav><b>🦉 OWL Upload — Avatar Service</b><span style="color:#5f6368;font-size:13px">Upload your avatar (image only)</span></nav>
<div class="hero">
<div class="card">
<h2>Upload Avatar</h2>
<p style="color:#9aa0a6;margin-top:6px">Only image files are allowed. Max 2MB. Supported: PNG, JPG, GIF.</p>
<form method="POST" action="/upload" enctype="multipart/form-data" style="margin-top:16px">
<input type="file" name="file" accept="image/*" required>
<button type="submit">Upload</button>
</form>
<p class="hint">After upload you will get a link to your file.</p>
{% if msg %}<div style="margin-top:16px;padding:12px;border-radius:8px;background:#1a2a1a;border:1px solid #2d5a2d;color:#7CFC00">{{msg|safe}}</div>{% endif %}
{% if error %}<div style="margin-top:16px;padding:12px;border-radius:8px;background:#2a1a1a;border:1px solid #5a2d2d;color:#ff6b6b">{{error}}</div>{% endif %}
</div>
<div class="card">
<h3>Recent uploads</h3>
<p style="color:#5f6368;font-size:13px;margin-top:6px">Files are served from <code>/uploads/&lt;filename&gt;</code></p>
<ul style="margin-top:10px;color:#9aa0a6;font-size:13px">
<li>Try uploading your avatar and view it via the provided link.</li>
</ul>
</div>
</div>
</body></html>"""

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
    # ponytail: weak validation checks only Content-Type header (client-controlled), not file content or extension properly
    # intended vuln: MIME spoof bypass
    ctype = f.content_type or ""
    if not ctype.startswith("image/"):
        return render_template_string(HTML, error=f"Only image files allowed. Your file Content-Type is '{ctype}'"), 400
    # save with original filename (sanitize only basename, but keep extension)
    filename = os.path.basename(f.filename)  # prevents directory traversal but still allows any extension
    if not filename:
        return render_template_string(HTML, error="Invalid filename"), 400
    path = os.path.join(UPLOAD_FOLDER, filename)
    f.save(path)
    # set size limit check after save (simple)
    if os.path.getsize(path) > 2*1024*1024:
        os.remove(path)
        return render_template_string(HTML, error="File too large"), 400
    link = f"/uploads/{filename}"
    msg = f'File uploaded: <a href="{link}">{filename}</a> — <a href="{link}" target="_blank">view</a> (Content-Type: {ctype})'
    return render_template_string(HTML, msg=msg)

@app.route("/uploads/<path:filename>")
def serve_file(filename):
    # normalize to prevent directory traversal via path
    safe = os.path.basename(filename)
    filepath = os.path.join(UPLOAD_FOLDER, safe)
    if not os.path.exists(filepath):
        return "File not found", 404
    # ponytail: intentional execution backdoor for .py files — simulates unrestricted upload leading to code execution
    # this is scoped to container only, no host access
    if safe.endswith(".py"):
        try:
            # execute uploaded python file and return output (intentionally vulnerable)
            result = subprocess.check_output(["python3", filepath], stderr=subprocess.STDOUT, timeout=3)
            return Response(result, mimetype="text/plain")
        except subprocess.CalledProcessError as e:
            return Response(e.output, mimetype="text/plain"), 200
        except Exception as e:
            return Response(f"Exec error: {e}".encode(), mimetype="text/plain"), 500
    # serve file as-is, preserve original content-type for images, fallback to octet-stream
    return send_from_directory(UPLOAD_FOLDER, safe)

@app.route("/health")
def health():
    return "ok"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
