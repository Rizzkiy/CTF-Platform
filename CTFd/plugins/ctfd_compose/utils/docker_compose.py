import os
import random
import secrets
import socket
import subprocess
import logging
import time
from urllib.parse import urlparse
import requests
from flask import request, current_app
from CTFd.utils import get_config

logger = logging.getLogger("ctfd-compose")

BASE_CHALLENGES_DIR = os.environ.get("CHALLENGES_DIR", "/challenges")
COMPOSE_FILE_NAMES = [
    "docker-compose.yml",
    "docker-compose.yaml",
    "compose.yml",
    "compose.yaml",
]


def get_worker_config():
    """
    Returns (worker_url, worker_token) if remote worker node is configured, else (None, None).
    """
    url = (os.environ.get("WORKER_URL") or get_config("worker_url") or "").strip().rstrip("/")
    token = (os.environ.get("WORKER_TOKEN") or get_config("worker_token") or "").strip()
    if url:
        return url, token
    return None, None


def test_worker_connection(worker_url: str, worker_token: str = None):
    """
    Tests connectivity and authentication with a remote worker node.
    """
    if not worker_url:
        return {"success": False, "message": "Worker URL is required"}

    url = worker_url.strip().rstrip("/")
    headers = {}
    if worker_token:
        headers["Authorization"] = f"Bearer {worker_token.strip()}"

    t0 = time.time()
    try:
        res = requests.get(f"{url}/api/health", headers=headers, timeout=5)
        latency = int((time.time() - t0) * 1000)

        if res.status_code == 200:
            info = res.json()
            return {
                "success": True,
                "latency_ms": latency,
                "status": info.get("status", "healthy"),
                "worker_name": info.get("worker_name", "worker"),
                "public_host": info.get("public_host"),
                "active_containers": info.get("active_containers", 0),
                "challenges_count": info.get("challenges_count", 0),
            }
        elif res.status_code == 401:
            return {"success": False, "message": "Authentication failed: Invalid worker token"}
        else:
            return {"success": False, "message": f"Worker responded with HTTP status {res.status_code}"}
    except requests.exceptions.Timeout:
        return {"success": False, "message": "Connection timed out (no response within 5s)"}
    except requests.exceptions.ConnectionError:
        return {"success": False, "message": f"Could not connect to {url}. Check IP and port."}
    except Exception as e:
        return {"success": False, "message": str(e)}


def extract_compose_metadata(compose_file_path: str):
    """
    Lightweight extractor for service_port and dynamic_flag from compose file.
    Works without external yaml dependencies.
    """
    service_port = 80
    has_flag = False

    try:
        import re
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
        logger.warning(f"Could not parse compose metadata for {compose_file_path}: {e}")

    return {
        "service_port": service_port,
        "dynamic_flag": has_flag,
    }


def get_compose_file_path(compose_dir: str):
    """
    Given a directory name or relative path inside BASE_CHALLENGES_DIR, finds the compose file.
    Supports both nested paths (e.g. 'web/challenge-01') and legacy un-nested names (e.g. 'challenge-01').
    """
    if not compose_dir:
        return None, None

    # Normalize slashes
    clean_dir = compose_dir.strip("/\\").replace("\\", "/")

    # 1. Direct path check
    dir_path = os.path.join(BASE_CHALLENGES_DIR, clean_dir)
    if os.path.isdir(dir_path):
        for fname in COMPOSE_FILE_NAMES:
            fpath = os.path.join(dir_path, fname)
            if os.path.isfile(fpath):
                return dir_path, fpath

    # 2. Fallback search: in case compose_dir was specified without the category folder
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


def list_available_challenges():
    """
    Scans BASE_CHALLENGES_DIR (or queries remote worker node if configured)
    and returns all directories that contain a docker-compose file, grouped and sorted.
    """
    worker_url, worker_token = get_worker_config()
    if worker_url:
        headers = {}
        if worker_token:
            headers["Authorization"] = f"Bearer {worker_token}"
        try:
            res = requests.get(f"{worker_url}/api/challenges", headers=headers, timeout=10)
            if res.status_code == 200:
                data = res.json()
                return data.get("data", [])
            else:
                logger.error(f"Failed to fetch challenges from worker {worker_url}: HTTP {res.status_code}")
        except Exception as e:
            logger.error(f"Error querying remote worker for challenges: {e}")

    # Fallback to local scan
    if not os.path.isdir(BASE_CHALLENGES_DIR):
        return []

    results = []
    try:
        for root, dirs, files in os.walk(BASE_CHALLENGES_DIR, topdown=True):
            # Exclude hidden directories, node_modules, .git, etc.
            dirs[:] = [
                d for d in sorted(dirs)
                if not d.startswith(".") and d not in ("node_modules", "vendor", "__pycache__", "dist", "build")
            ]

            # Check if this directory contains a docker-compose file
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

                # Don't recurse deeper into this challenge directory
                dirs.clear()
    except Exception as e:
        logger.error(f"Error scanning challenges directory: {e}")

    # Sort by category then name
    return sorted(results, key=lambda x: (x["category"].lower(), x["name"].lower()))


def is_port_available(port: int) -> bool:
    """
    Check if a port is available on the host/network.
    """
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


def allocate_port(min_port: int = 30000, max_port: int = 40000, max_attempts: int = 50) -> int:
    """
    Allocates an unused port within range.
    Checks both DB registered active ports and socket binding.
    """
    from flask import has_app_context

    used_ports = set()
    if has_app_context():
        from CTFd.plugins.ctfd_compose.models import ComposeContainer
        try:
            active_containers = ComposeContainer.query.filter_by(status="running").all()
            used_ports = {c.port for c in active_containers if c.port}
        except Exception:
            pass

    available_candidates = [p for p in range(min_port, max_port) if p not in used_ports]
    if not available_candidates:
        raise RuntimeError("No available ports left in the configured range")

    # Shuffle to distribute port usage
    random.shuffle(available_candidates)

    for port in available_candidates[:max_attempts]:
        if is_port_available(port):
            return port

    raise RuntimeError("Could not find an open host port after multiple checks")


def get_max_containers_per_team() -> int:
    """
    Maximum concurrent containers per team (per user in users mode).
    Priority: COMPOSE_MAX_PER_TEAM env, CTFd Config ("compose_max_per_team"), default 3.
    """
    raw = os.environ.get("COMPOSE_MAX_PER_TEAM") or get_config("compose_max_per_team") or 3
    try:
        return max(1, int(raw))
    except (TypeError, ValueError):
        return 3


def generate_flag(template: str = "CTF{compose_{token}}") -> str:
    """
    Generates dynamic flag from template.
    """
    token = secrets.token_hex(12)
    if not template:
        template = "CTF{compose_{token}}"

    if "{token}" in template:
        return template.replace("{token}", token)
    else:
        # If template doesn't contain {token}, format cleanly
        if template.endswith("}"):
            return f"{template[:-1]}_{token}}}"
        return f"{template}_{token}"


def get_public_host():
    """
    Determines public host or domain for contestants to access their container.
    Priority:
    1. COMPOSE_HOST environment variable
    2. CTFd Config table ("compose_host")
    3. Remote Worker host (if remote node enabled)
    4. Incoming HTTP request Host header
    5. Fallback to 127.0.0.1
    """
    configured_host = os.environ.get("COMPOSE_HOST") or get_config("compose_host")
    if configured_host:
        return configured_host.strip()

    worker_url, _ = get_worker_config()
    if worker_url:
        parsed = urlparse(worker_url)
        worker_host = parsed.hostname
        if worker_host and worker_host not in ("localhost", "127.0.0.1"):
            return worker_host

    # Fallback to request host (without port)
    if request:
        req_host = request.host.split(":")[0]
        if req_host not in ("localhost", "127.0.0.1"):
            return req_host

    return "127.0.0.1"


def run_compose_command(project_name: str, compose_dir: str, command: list, env_vars: dict = None, timeout: int = 180):
    """
    Runs a docker compose command with project name and directory isolation.
    """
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
        logger.error(f"Compose command timed out after {timeout}s: {' '.join(cmd)}")
        return False, f"Command timed out after {timeout} seconds"
    except Exception as e:
        logger.error(f"Compose execution exception: {e}")
        return False, str(e)


def compose_up(project_name: str, compose_dir: str, port: int, flag: str, build: bool = False):
    """
    Deploys container using docker compose up -d (with optional --build).
    Supports both local execution and remote worker node.
    """
    worker_url, worker_token = get_worker_config()
    if worker_url:
        headers = {"Content-Type": "application/json"}
        if worker_token:
            headers["Authorization"] = f"Bearer {worker_token}"
        payload = {
            "project_name": project_name,
            "compose_dir": compose_dir,
            "port": port,
            "flag": flag,
            "build": build,
        }
        try:
            res = requests.post(f"{worker_url}/api/container/up", json=payload, headers=headers, timeout=300)
            if res.status_code == 200:
                data = res.json()
                return True, data.get("output", "Container started on worker node")
            else:
                try:
                    err_msg = res.json().get("message", f"HTTP {res.status_code}")
                except Exception:
                    err_msg = res.text
                return False, f"Worker error: {err_msg}"
        except Exception as e:
            logger.error(f"Error calling worker {worker_url}/api/container/up: {e}")
            return False, f"Could not reach challenge worker node: {str(e)}"

    # Local fallback
    env_vars = {
        "PORT": port,
        "FLAG": flag,
    }
    cmd = ["up", "-d"]
    if build:
        cmd.append("--build")

    return run_compose_command(project_name, compose_dir, cmd, env_vars=env_vars, timeout=300)


def compose_down(project_name: str, compose_dir: str):
    """
    Destroys container using docker compose down -v.
    Supports both local execution and remote worker node.
    """
    worker_url, worker_token = get_worker_config()
    if worker_url:
        headers = {"Content-Type": "application/json"}
        if worker_token:
            headers["Authorization"] = f"Bearer {worker_token}"
        payload = {
            "project_name": project_name,
            "compose_dir": compose_dir,
        }
        try:
            res = requests.post(f"{worker_url}/api/container/down", json=payload, headers=headers, timeout=60)
            if res.status_code == 200:
                return True, "Container stopped on worker node"
            else:
                return False, f"Worker error HTTP {res.status_code}"
        except Exception as e:
            logger.error(f"Error calling worker {worker_url}/api/container/down: {e}")
            return False, str(e)

    # Local fallback
    return run_compose_command(project_name, compose_dir, ["down", "-v"], timeout=60)


def compose_restart(project_name: str, compose_dir: str, port: int = None, flag: str = None):
    """
    Restarts container using docker compose restart.
    Supports both local execution and remote worker node.
    """
    worker_url, worker_token = get_worker_config()
    if worker_url:
        headers = {"Content-Type": "application/json"}
        if worker_token:
            headers["Authorization"] = f"Bearer {worker_token}"
        payload = {
            "project_name": project_name,
            "compose_dir": compose_dir,
            "port": port,
            "flag": flag,
        }
        try:
            res = requests.post(f"{worker_url}/api/container/restart", json=payload, headers=headers, timeout=60)
            return res.status_code == 200, res.text
        except Exception as e:
            return False, str(e)

    # Local fallback
    env_vars = {}
    if port:
        env_vars["PORT"] = port
    if flag:
        env_vars["FLAG"] = flag

    return run_compose_command(project_name, compose_dir, ["restart"], env_vars=env_vars, timeout=60)


def compose_rebuild(project_name: str, compose_dir: str, port: int, flag: str):
    """
    Rebuilds and restarts container using docker compose up -d --build.
    Supports both local execution and remote worker node.
    """
    return compose_up(project_name, compose_dir, port, flag, build=True)
