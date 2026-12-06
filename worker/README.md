# ⚡ CTFd-Compose Remote Worker Node (Server B)

The Worker Node is a lightweight service that runs on **Server B (Challenge Server)** to execute and manage challenge containers in isolation from the main server (CTFd Master).

---

## 🚀 Setup Guide for Server B (Challenge Server)

### 1. Prerequisites
- **Docker** and **Docker Compose** installed on Server B.
- Port `8080` (Worker API) reachable from Server A (CTFd Master).
- The port range `30000–40000` (participant container ports) open to the public/participants.

### 2. Copy the Challenge and Worker Folders to Server B
On Server B, prepare this folder structure:
```text
/opt/ctfd-worker/
├── challenges/          <-- All challenge folders (web/, pwn/, etc.)
└── worker/              <-- This worker service folder
    ├── Dockerfile
    ├── docker-compose.yml
    ├── server.py
    └── .env
```

### 3. Configure `.env`
Inside the `worker/` folder, create a `.env` file (or copy it from `.env.example`):
```bash
cp .env.example .env
nano .env
```
Fill it in with:
```env
WORKER_PORT=8080
WORKER_TOKEN=your_secret_token_here
PUBLIC_HOST=chal.yourdomain.com   # or Server B's public IP
```

### 4. Start the Worker on Server B
```bash
cd /opt/ctfd-worker/worker
docker compose up -d --build
```

Check whether the worker is running:
```bash
curl http://localhost:8080/api/health
```
It should return: `{"status": "healthy", ...}`.

---

## 🔗 Connect to Server A (CTFd Master)

1. Open the **CTFd Admin Panel** on Server A in a browser.
2. Open the **Compose** menu (`/admin/compose`).
3. In the **Remote Worker Node Configuration** card:
   - Enter the **Worker URL**: `http://SERVER_B_IP:8080` (or your worker domain).
   - Enter the **Worker Secret Token**: `your_secret_token_here`.
   - Click **Test Connection** (a green *"Connected successfully"* notice should appear).
   - Click **Save Node Settings**.

Done! All challenges will now be built, started, and stopped automatically on Server B while Server A stays secure and lightweight.
