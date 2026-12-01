import os
import re
import socket
import secrets
import logging
import subprocess
from functools import wraps
from flask import Flask, request, jsonify

logging.basicConfig(level=logging.INFO, format="[%(asctime)s] %(levelname)s: %(message)s")
logger = logging.getLogger("ctfd-compose-worker")

app = Flask(__name__)

# Configurations
BASE_CHALLENGES_DIR = os.environ.get("CHALLENGES_DIR", "/challenges")
WORKER_TOKEN = os.environ.get("WORKER_TOKEN", "").strip()
PUBLIC_HOST = os.environ.get("PUBLIC_HOST", "").strip()
PORT_MIN = int(os.environ.get("PORT_MIN", 30000))
PORT_MAX = int(os.environ.get("PORT_MAX", 40000))

COMPOSE_FILE_NAMES = [
    "docker-compose.yml",
    "docker-compose.yaml",
    "compose.yml",
    "compose.yaml",
]


def require_auth(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not WORKER_TOKEN:
            # If no token configured on worker, allow (development mode)
            return f(*args, **kwargs)

        auth_header = request.headers.get("Authorization", "")
        token = ""
        if auth_header.startswith("Bearer "):
            token = auth_header.split(" ", 1)[1].strip()
        else:
            token = request.headers.get("X-Worker-Token", "").strip()

        if not token or not secrets.compare_digest(token, WORKER_TOKEN):
            return jsonify({"success": False, "message": "Unauthorized: invalid worker token"}), 401

        return f(*args, **kwargs)
    return decorated


def get_public_host():
    if PUBLIC_HOST:
        return PUBLIC_HOST
    if request:
        req_host = request.host.split(":")[0]
        if req_host not in ("localhost", "127.0.0.1"):
            return req_host
    return "127.0.0.1"


def is_port_available(port: int) -> bool:
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(("0.0.0.0", port))
        if socket.has_ipv6:
            try:
                with socket.socket(socket.AF_INET6, socket.SOCK_STREAM) as s6:
                    s6.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                    s6.bind(("::", port))
            except socket.error:
                return False
        return True
    except socket.error:
        return False


def allocate_port() -> int:
    import random
    candidates = list(range(PORT_MIN, PORT_MAX))
    random.shuffle(candidates)
    for p in candidates[:50]:
        if is_port_available(p):
            return p
    raise RuntimeError("No available ports found in configured range")


def get_compose_file_path(compose_dir: str):
    if not compose_dir:
        return None, None

    clean_dir = compose_dir.strip("/\\").replace("\\", "/")

    # 1. Direct path check
    dir_path = os.path.join(BASE_CHALLENGES_DIR, clean_dir)
    if os.path.isdir(dir_path):
        for fname in COMPOSE_FILE_NAMES:
            fpath = os.path.join(dir_path, fname)
            if os.path.isfile(fpath):
                return dir_path, fpath

    # 2. Fallback search by basename
    target_basename = os.path.basename(clean_dir)
    if os.path.isdir(BASE_CHALLENGES_DIR):
        for root, dirs, files in os.walk(BASE_CHALLENGES_DIR):
            dirs[:] = [
                d for d in dirs
                if not d.startswith(".") and d not in ("node_modules", "vendor", "__pycache__", "dist", "build")
            ]
            if os.path.basename(root) == target_basename:
                for fname in COMPOSE_FILE_NAMES:
                    fpath = os.path.join(root, fname)
                    if os.path.isfile(fpath):
                        return root, fpath

    return None, None


def extract_compose_metadata(compose_file_path: str):
    service_port = 80
    has_flag = False

    try:
        with open(compose_file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        if "${FLAG}" in content or "$FLAG" in content:
            has_flag = True

        port_match = re.search(r'-\s*["\']?[^:\s"\']+?:(\d+)["\']?', content)
        if port_match:
            service_port = int(port_match.group(1))
        else:
            single_port = re.search(r'-\s*["\']?(\d{2,5})["\']?', content)
            if single_port:
                service_port = int(single_port.group(1))
    except Exception as e:
        logger.warning(f"Metadata extract warning for {compose_file_path}: {e}")

    return {
        "service_port": service_port,
        "dynamic_flag": has_flag,
    }


def list_available_challenges():
    if not os.path.isdir(BASE_CHALLENGES_DIR):
        return []

    results = []
    try:
        for root, dirs, files in os.walk(BASE_CHALLENGES_DIR, topdown=True):
            dirs[:] = [
                d for d in sorted(dirs)
                if not d.startswith(".") and d not in ("node_modules", "vendor", "__pycache__", "dist", "build")
            ]

            compose_fname = next((f for f in COMPOSE_FILE_NAMES if f in files), None)
            if compose_fname and root != BASE_CHALLENGES_DIR:
                rel_path = os.path.relpath(root, BASE_CHALLENGES_DIR)
                parts = rel_path.split(os.sep)

                if len(parts) > 1:
                    category = parts[0]
                    chall_name = parts[-1]
                else:
                    category = "General"
                    chall_name = parts[0]

                compose_fpath = os.path.join(root, compose_fname)
                meta = extract_compose_metadata(compose_fpath)

                cat_lower = category.lower()
                if any(k in cat_lower for k in ("pwn", "nc", "tcp", "bin")):
                    redirect_type = "direct"
                else:
                    redirect_type = "http"

                results.append({
                    "path": rel_path.replace("\\", "/"),
                    "name": chall_name,
                    "category": category,
                    "service_port": meta["service_port"],
                    "redirect_type": redirect_type,
                    "dynamic_flag": meta["dynamic_flag"],
                })

                dirs.clear()
    except Exception as e:
        logger.error(f"Error scanning challenges directory: {e}")

    return sorted(results, key=lambda x: (x["category"].lower(), x["name"].lower()))


def run_compose_command(project_name: str, compose_dir: str, command: list, env_vars: dict = None, timeout: int = 180):
    dir_path, compose_file = get_compose_file_path(compose_dir)
    if not compose_file:
        return False, f"Compose directory '{compose_dir}' or docker-compose.yml not found in {BASE_CHALLENGES_DIR}"

    cmd = [
        "docker",
        "compose",
        "-p",
        project_name,
        "--project-directory",
        dir_path,
        "-f",
        compose_file,
    ] + command

    env = os.environ.copy()
    if env_vars:
        for k, v in env_vars.items():
            env[k] = str(v)

    logger.info(f"Executing: {' '.join(cmd)} (project: {project_name})")

    try:
        res = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            env=env,
            timeout=timeout,
        )
        if res.returncode == 0:
            return True, res.stdout
        else:
            err_msg = res.stderr or res.stdout
            logger.error(f"Compose error ({res.returncode}): {err_msg}")
            return False, err_msg
    except subprocess.TimeoutExpired:
        return False, f"Command timed out after {timeout} seconds"
    except Exception as e:
        return False, str(e)


# ==========================================
# Worker API Routes
# ==========================================

@app.route("/api/health", methods=["GET"])
def health():
    # Count active containers running with ctfd_ prefix
    active_count = 0
    try:
        ps = subprocess.run(
            ["docker", "ps", "--filter", "name=ctfd_", "--format", "{{.ID}}"],
            stdout=subprocess.PIPE,
            text=True,
            timeout=5
        )
        if ps.returncode == 0:
            active_count = len([x for x in ps.stdout.strip().split("\n") if x])
    except Exception:
        pass

    return jsonify({
        "status": "healthy",
        "version": "1.0.0",
        "worker_name": os.environ.get("WORKER_NAME", "remote-challenge-worker"),
        "public_host": get_public_host(),
        "active_containers": active_count,
        "challenges_count": len(list_available_challenges()),
    })


@app.route("/api/challenges", methods=["GET"])
@require_auth
def get_challenges():
    challs = list_available_challenges()
    return jsonify({
        "success": True,
        "data": challs,
        "count": len(challs)
    })


@app.route("/api/container/up", methods=["POST"])
@require_auth
def container_up():
    data = request.get_json() or {}
    project_name = data.get("project_name")
    compose_dir = data.get("compose_dir")
    port = data.get("port")
    flag = data.get("flag", "CTF{dynamic_flag}")
    build = bool(data.get("build", False))

    if not project_name or not compose_dir:
        return jsonify({"success": False, "message": "Missing project_name or compose_dir"}), 400

    if not port:
        try:
            port = allocate_port()
        except Exception as e:
            return jsonify({"success": False, "message": f"Port allocation failed: {e}"}), 500

    env_vars = {
        "PORT": port,
        "FLAG": flag,
    }
    cmd = ["up", "-d"]
    if build:
        cmd.append("--build")

    success, output = run_compose_command(project_name, compose_dir, cmd, env_vars=env_vars, timeout=300)
    if not success:
        return jsonify({"success": False, "message": f"Compose up failed: {output}"}), 500

    host = get_public_host()
    return jsonify({
        "success": True,
        "port": port,
        "host": host,
        "project_name": project_name,
        "output": output
    })


@app.route("/api/container/down", methods=["POST"])
@require_auth
def container_down():
    data = request.get_json() or {}
    project_name = data.get("project_name")
    compose_dir = data.get("compose_dir")

    if not project_name or not compose_dir:
        return jsonify({"success": False, "message": "Missing project_name or compose_dir"}), 400

    success, output = run_compose_command(project_name, compose_dir, ["down", "-v"], timeout=60)
    return jsonify({
        "success": success,
        "message": output if not success else "Container stopped and deleted",
    })


@app.route("/api/container/restart", methods=["POST"])
@require_auth
def container_restart():
    data = request.get_json() or {}
    project_name = data.get("project_name")
    compose_dir = data.get("compose_dir")
    port = data.get("port")
    flag = data.get("flag")

    env_vars = {}
    if port:
        env_vars["PORT"] = port
    if flag:
        env_vars["FLAG"] = flag

    success, output = run_compose_command(project_name, compose_dir, ["restart"], env_vars=env_vars, timeout=60)
    return jsonify({
        "success": success,
        "message": output if not success else "Container restarted",
    })


@app.route("/api/container/rebuild", methods=["POST"])
@require_auth
def container_rebuild():
    data = request.get_json() or {}
    project_name = data.get("project_name")
    compose_dir = data.get("compose_dir")
    port = data.get("port")
    flag = data.get("flag")

    env_vars = {}
    if port:
        env_vars["PORT"] = port
    if flag:
        env_vars["FLAG"] = flag

    success, output = run_compose_command(project_name, compose_dir, ["up", "-d", "--build"], env_vars=env_vars, timeout=300)
    return jsonify({
        "success": success,
        "message": output if not success else "Container rebuilt and started",
    })


if __name__ == "__main__":
    port = int(os.environ.get("WORKER_PORT", 8080))
    app.run(host="0.0.0.0", port=port)
