import os
from flask import Flask, jsonify

app = Flask(__name__)
FLAG = open("/app/flag.txt").read().strip() if os.path.exists("/app/flag.txt") else "OWL{dummy11}"


@app.route("/")
def index():
    return jsonify(service="owl-internal", status="ok", hint="try /status and /admin/flag")


@app.route("/status")
def status():
    return jsonify(service="owl-internal", env="internal", endpoints=["/", "/status", "/admin/flag"])


@app.route("/admin/flag")
def flag():
    return jsonify(flag=FLAG)


@app.route("/health")
def health():
    return "ok"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
