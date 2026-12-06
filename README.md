# 🚩 CTF-Platform (CTFd Dynamic Platform)

[![Docker Compose](https://img.shields.io/badge/Docker%20Compose-Ready-blue?logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![CTFd Version](https://img.shields.io/badge/CTFd-v3.7+-red.svg?logo=ctfd&logoColor=white)](https://github.com/CTFd/CTFd)
[![Plugin](https://img.shields.io/badge/Plugin-CTFd--Compose-0db7ed.svg?logo=docker&logoColor=white)](CTFd/plugins/ctfd_compose)
[![Theme](https://img.shields.io/badge/Theme-Owl%20CTF-ff1a1a.svg?logo=firefoxbrowser&logoColor=white)](CTFd/themes/owl-ctf)
[![Nginx](https://img.shields.io/badge/Reverse%20Proxy-Nginx-009639.svg?logo=nginx&logoColor=white)](https://nginx.org/)
[![Database](https://img.shields.io/badge/Database-MariaDB%2010.11-003545.svg?logo=mariadb&logoColor=white)](https://mariadb.org/)
[![Cache](https://img.shields.io/badge/Cache-Redis%204-DC382D.svg?logo=redis&logoColor=white)](https://redis.io/)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-green.svg)](LICENSE)

> **An all-in-one, ready-to-use CTF platform built on modern CTFd, with dynamic multi-service Docker containers (`docker-compose.yml`), a multi-server architecture (Master-Worker), dynamic anti-cheat flags, and the premium Owl CTF theme.**

This platform is built for CTF organizers (schools, universities, communities, and corporate or national-scale events) that want stable, easy-to-maintain, and fast-to-deploy dynamic challenge infrastructure without the complexity of Docker Swarm or an FRP proxy.

---

## 📌 Table of Contents
- [✨ Key Features](#-key-features)
- [🏗 System Architecture](#-system-architecture)
  - [1. Standalone Mode (Single Server)](#1-standalone-mode-single-server)
  - [2. Distributed Multi-Server Mode (Master-Worker)](#2-distributed-multi-server-mode-master-worker)
- [🏁 Quick Start](#-quick-start)
  - [Option A: Standalone Mode (Single Server)](#option-a-standalone-mode-single-server)
  - [Option B: Multi-Server Mode (Server A Master & Server B Worker)](#option-b-multi-server-mode-server-a-master--server-b-worker)
- [📦 Creating Dynamic Docker Challenges](#-creating-dynamic-docker-challenges)
  - [1. Challenge Directory Structure](#1-challenge-directory-structure)
  - [2. Special Variables: `${PORT}` and `${FLAG}`](#2-special-variables-port-and-flag)
  - [3. Web Challenge Example (HTTP)](#3-web-challenge-example-http)
  - [4. Pwn / Netcat Challenge Example (TCP)](#4-pwn--netcat-challenge-example-tcp)
  - [5. Complex Multi-Container Example (Web + DB)](#5-complex-multi-container-example-web--db)
  - [6. Registering a Challenge in the CTFd Admin Panel](#6-registering-a-challenge-in-the-ctfd-admin-panel)
- [🛡️ Admin Dashboard Features (`/admin/compose`)](#️-admin-dashboard-features-admincompose)
- [🦉 Enabling the Owl CTF Theme](#-enabling-the-owl-ctf-theme)
- [🧹 Maintenance & Full Reset (Fresh Install)](#-maintenance--full-reset-fresh-install)
- [❓ FAQ & Troubleshooting](#-faq--troubleshooting)
- [📄 License & Credits](#-license--credits)

---

## ✨ Key Features

### 🐳 1. Dynamic Multi-Container Challenges with Docker Compose
* **Native Multi-Service:** Build complex challenges that need more than one container (for example Web + MySQL + Redis, or Web + Headless Chrome Bot) with a single `docker-compose.yml` file.
* **No Docker Swarm:** Runs directly on a regular standalone Docker Engine, which is more stable and avoids overlay network race conditions.
* **Direct Port Allocation:** Uses random host port mapping (default `30000–40000`), which is safe and fast with no extra reverse proxy overhead.

### 🌐 2. Flexible Deployment: Standalone & Multi-Server (Master-Worker)
* **Standalone Mode:** Every service (CTFd, Nginx, database, Redis, and all participant containers) runs on one server. Ideal for simulations, workshops, or internal events.
* **Multi-Server Mode (Master-Worker):** The CTFd master runs on Server A while challenge containers execute on an isolated Server B (Worker Node). Servers communicate through a REST API protected by a Bearer token.

### 👥 3. Team-Shared Container Instances
* **One Container per Team per Challenge:** The first team member who launches a challenge creates the instance. Every other member of the same team sees it as running and can use the same host and port.
* **Shared Flag:** Any team member can submit the flag generated for the shared container.
* **Shared Teardown:** Destroying the container or solving the challenge stops it for the whole team.
* **Per-Team Container Quota:** Each team may run at most **3 containers at once** by default. To start another challenge, the team must destroy one of its running containers first.
* **Users Mode Fallback:** When CTFd runs in users mode instead of teams mode, all of the above applies per individual user.

### 🚩 4. Dynamic Flag & Solved-State Protection
* **Unique Flag per Container:** Every container instance receives a different flag automatically through the `${FLAG}` environment variable.
* **Automatic Verification:** The generated flag is stored in the database and validated when a participant submits it.
* **Solved Lock:** When the challenge is solved, every container owned by that team for the challenge is stopped and removed automatically to save server resources.

### ⏱️ 5. Complete Participant Controls
* **Launch & Countdown Timer:** Participants start a challenge instance with one click and see a real-time countdown for the remaining time.
* **Renew Time:** Participants can extend a container's lifetime up to the limit configured by the admin.
* **Manual Destroy:** Participants can stop and clean up a shared team container at any time.

### 🧹 6. Automatic Background Cleanup Worker
* A background worker checks for expired containers every 15 seconds and runs `docker compose down -v` cleanly, including related volumes.

### 🎛️ 7. Full Admin Management Dashboard
* Real-time monitoring of all running containers at `/admin/compose`.
* Detailed information: user account, related challenge, host port, generated flag, and remaining lifetime.
* Instant actions: **Restart**, **Rebuild & Start**, and **Force Destroy**.
* Automatic detection of challenge folder structures inside the `challenges/` directory.
* Node runner configuration (Local vs Remote Worker) and public host IP/domain configuration directly from the web interface.

### 🎨 8. Bundled Premium Owl CTF Theme
* Includes the custom **Owl CTF** theme with a *Dark Obsidian & Crimson Glassmorphism* look, designed by SMKN 8 Malang together with [@Rizzkiy](https://github.com/Rizzkiy).
* Ships with glitch typography effects, a live arena countdown, modern animations, category filters, sound FX, and a special Halloween edition.

---

## 🏗 System Architecture

### 1. Standalone Mode (Single Server)
Every CTFd component and challenge instance runs on the same machine:
```
                     [ Participant (Browser / Netcat) ]
                                    |
         +--------------------------+--------------------------+
         |                                                     |
         v (Port 80 / 8000)                                    v (Port 30000 - 40000)
    [ Nginx / CTFd ]                                     [ Host Docker Engine ]
         |                                                     |
         | (Mount /var/run/docker.sock)                        | (Isolated Containers)
         v                                                     v
   [ Plugin ctfd_compose ] ----- docker compose ----> [ Team A instance (web) ]
   (DB: MariaDB & Cache: Redis)                       [ Team B instance (pwn) ]
```

### 2. Distributed Multi-Server Mode (Master-Worker)
The CTFd dashboard is separated from the challenge container host for security isolation and scalability:
```
                     [ Participant (Browser / Netcat) ]
                        /                         \
          (CTFd Web Access)                  (HTTP / Netcat Access)
               /                                      \
              v                                        v
   +---------------------+                  +---------------------+
   |   SERVER A (Master) |                  |   SERVER B (Worker) |
   |---------------------|                  |---------------------|
   | • Nginx (Port 80)   |                  | • Docker Engine     |
   | • CTFd Web UI       | --- REST API --> | • ctfd-compose-worker|
   | • MariaDB Database  |    (Token Auth)  |   (Port 8080)       |
   | • Redis Cache       |                  | • challenges/ folder|
   | • Compose Plugin    |                  | • Dynamic Containers|
   |   (Sends Commands)  |                  |   (Port 30000-40000)|
   +---------------------+                  +---------------------+
```

---

## 🏁 Quick Start

### Option A: Standalone Mode (Single Server)
The fastest way to run the whole platform on one server or a test laptop:

1. **Prerequisites:**
   - A Linux OS with **Docker Engine** and **Docker Compose** installed.
   - The user has access to the Docker socket (`/var/run/docker.sock`).

2. **Clone & Run:**
   ```bash
   git clone https://github.com/Rizzkiy/CTF-Platform.git
   cd CTF-Platform

   # Build and start all containers
   docker compose up -d --build
   ```

3. **Access CTFd:**
   - Open **`http://localhost`** or `http://YOUR-SERVER-IP` in a browser.
   - Complete the initial CTFd setup wizard to create the competition name and administrator account.

---

### Option B: Multi-Server Mode (Server A Master & Server B Worker)
Recommended for large production events to keep the main server stable and secure.

#### Stage 1: Set Up Server B (Challenge Server / Worker Node)
1. Copy the `worker/` and `challenges/` folders to Server B:
   ```bash
   mkdir -p /opt/ctfd-worker
   scp -r worker challenges user@SERVER_B_IP:/opt/ctfd-worker/
   ```
2. On Server B, enter the worker folder and create a `.env` file:
   ```bash
   cd /opt/ctfd-worker/worker
   cp .env.example .env
   nano .env
   ```
   Adjust its contents:
   ```env
   WORKER_PORT=8080
   WORKER_TOKEN=make_a_long_secret_token_here_12345
   PUBLIC_HOST=chal.yourdomain.com  # or Server B's public IP
   PORT_MIN=30000
   PORT_MAX=40000
   CHALLENGES_DIR=/challenges
   ```
3. Start the worker on Server B:
   ```bash
   docker compose up -d --build
   ```
4. Verify the worker is running by checking the health endpoint:
   ```bash
   curl http://localhost:8080/api/health
   # Expected response: {"status": "healthy", ...}
   ```

#### Stage 2: Set Up Server A (CTFd Master)
1. On Server A, start CTFd:
   ```bash
   cd /path/to/CTF-Platform
   docker compose up -d --build
   ```
2. Open a browser and log in as Admin on Server A:
   - Navigate to the **Compose** menu in the admin navbar (`http://server-a/admin/compose`).
   - Find the **Challenge Runner Node Configuration** card.
   - Enter the **Worker URL**: `http://SERVER_B_IP:8080`
   - Enter the **Worker Secret Token**: the same secret token configured on Server B.
   - Click **Test Connection** (a green *Connected successfully* notification should appear).
   - Click **Save Node Settings**.

3. **Done!** From now on, creating, renewing, and destroying challenge containers is automatically routed to Server B.

---

## 📦 Creating Dynamic Docker Challenges

### 1. Challenge Directory Structure
All challenges live inside the `challenges/` directory. You can group them into subcategories such as `web/`, `pwn/`, `crypto/`, `reverse/`, and so on:

```text
challenges/
├── web/
│   ├── web_sample/
│       ├── docker-compose.yml
│       ├── Dockerfile
│       └── server.py
├── pwn/
    └── pwn_sample/
        ├── docker-compose.yml
        ├── Dockerfile
        └── server.py
```

> 💡 **Automatic Subcategory Detection:**
> When an admin creates a new challenge, the directory dropdown automatically shows grouped subcategories (`── WEB ──`, `── PWN ──`, and so on) and fills in the configuration form automatically from the compose file contents.
>
> ⚠️ Only directories that contain a compose file are listed: `docker-compose.yml`, `docker-compose.yaml`, `compose.yml`, or `compose.yaml`. A folder with only a `Dockerfile` will not appear.

---

### 2. Special Variables: `${PORT}` and `${FLAG}`
Use the following standard environment variables inside `docker-compose.yml`:
* **`${PORT}`**: The dynamic host port allocated automatically by CTFd (range `30000–40000`).
* **`${FLAG}`**: A random dynamic flag generated specifically for the container instance.

---

### 3. Web Challenge Example (HTTP)
Example from `challenges/web/web_sample/docker-compose.yml`:
```yaml
services:
  chall:
    build: .
    ports:
      - "${PORT}:8000"
    environment:
      - FLAG=${FLAG}
```

Inside your web application code (PHP/Python/Node.js), simply read the `FLAG` environment variable:
```python
# Python standard library example
import os
FLAG = os.environ.get("FLAG", "CTF{default_local_flag}")
```

---

### 4. Pwn / Netcat Challenge Example (TCP)
Example from `challenges/pwn/pwn_sample/docker-compose.yml`:
```yaml
services:
  chall:
    build: .
    ports:
      - "${PORT}:1337"
    environment:
      - FLAG=${FLAG}
```

Participants will receive direct connection instructions:
```bash
nc <host> <port>
```

---

### 5. Complex Multi-Container Example (Web + DB)
This is the main advantage of the `docker compose` architecture over older single-container platforms. You can deploy a complete multi-service stack:

```yaml
services:
  web:
    build: ./web
    ports:
      - "${PORT}:80"
    environment:
      - DB_HOST=db
      - DB_USER=ctf_user
      - DB_PASS=ctf_pass
      - DB_NAME=challenge_db
      - FLAG=${FLAG}
    depends_on:
      - db
    restart: unless-stopped

  db:
    image: mariadb:10.11
    environment:
      - MARIADB_ROOT_PASSWORD=supersecretroot
      - MARIADB_DATABASE=challenge_db
      - MARIADB_USER=ctf_user
      - MARIADB_PASSWORD=ctf_pass
    volumes:
      - ./init.sql:/docker-entrypoint-initdb.d/init.sql:ro
    restart: unless-stopped
```

---

### 6. Registering a Challenge in the CTFd Admin Panel
1. Log in to the **CTFd Admin Panel**.
2. Open the **Challenges** menu and click **+ Create Challenge**.
3. For the challenge type, select **`compose`**.
4. Fill in the form:
   * **Name**: Challenge name (for example: *Dragonfly Marketplace*).
   * **Category**: Challenge category (Web / Pwn / Crypto / Forensics).
   * **Compose Directory**: Select the challenge directory from the dropdown (for example: `web/web_sample`).
   * **Service Port**: Internal container port to expose (for example `8000` for the sample web challenge, `1337` for a pwn challenge).
   * **Connection Protocol**: Choose `HTTP` (web link) or `Direct / Netcat` (`nc host port`). For the crypto `ITS_Raya_Signature` challenge, choose `Direct / Netcat`.
   * **Container Lifetime**: Maximum active container lifetime in seconds (default `1200` = 20 minutes).
   * **Max Extensions**: Maximum number of time extensions per container (default `3`).
   * **Dynamic Flag per Container**: Enable so every container instance receives a different flag.
   * **Dynamic Flag Template**: The flag generation pattern, for example `CTF{compose_{token}}`.
5. Click **Create** and change the challenge status to **Visible**.
6. Participants can now open the challenge and click the **🚀 Launch Team Instance** button.

> The limit of 3 concurrent containers per team can be changed with the `COMPOSE_MAX_PER_TEAM` environment variable or the `compose_max_per_team` CTFd config value.

---

## 🛡️ Admin Dashboard Features (`/admin/compose`)

Open the **Compose Containers** menu in the admin navigation bar to access the infrastructure control room:
* 📊 **Real-Time Stats:** Number of active containers, detected challenge folders, and runner node status.
* 📋 **Active Containers Table:**
  * Shows the owning user/team, challenge name, compose path, mapped host port, active flag, and remaining duration.
  * 🔄 **Restart:** Restarts the container (`docker compose restart`).
  * 🔨 **Rebuild & Start:** Rebuilds the image from source and starts it again (`docker compose up -d --build`).
  * 🗑 **Force Destroy:** Stops and cleans up the instance immediately (`docker compose down -v`).
* ⚙️ **Public Host Configuration:** Sets the public IP/domain shown to participants after a container is deployed.
* 🌐 **Runner Node Configuration:** Switch between *Local Docker* and *Remote Worker Node* at any time without restarting the CTFd service.

---

## 🦉 Enabling the Owl CTF Theme

This platform ships with the official **Owl CTF** and **Owl CTF Halloween Edition** custom themes:
1. Log in to the **CTFd Admin Panel**.
2. Click **Config** -> **Theme**.
3. In the **Theme** dropdown, select:
   * **`owl-ctf`**: The standard *Dark Obsidian & Crimson Glassmorphism* theme.
   * **`owl-ctf-halloween`**: A special pumpkin-and-bat dark edition.
4. Click **Update**.
5. Reload the homepage to enjoy the immersive hacking arena look!

---

## 🧹 Maintenance & Full Reset (Fresh Install)

If an event is over and you want to clear all data (competition database, user accounts, uploaded files, Redis cache, and any running containers) before starting a new event:

```bash
# Run the cleanup script
./reset.sh

# Rebuild the new system
docker compose up -d --build
```

> ⚠️ **Warning:** The `./reset.sh` script deletes the `.data/` folder and the `.ctfd_secret_key` file. Make sure you have a backup if you still need data from the previous competition!

---

## ❓ FAQ & Troubleshooting

#### 1. Participants cannot open challenge links (Connection Refused / Timeout)
* Make sure your firewall or VPS Security Group allows the public port range **`30000–40000`** (TCP).
* Make sure the **Public Host** configuration at `/admin/compose` or the `COMPOSE_HOST` environment variable points to the correct public IP or server domain, not `127.0.0.1` or `localhost`.

#### 2. Containers are not removed automatically when time runs out
* The background cleanup service runs every 15 seconds. Wait a moment or inspect the CTFd container logs:
  ```bash
  docker compose logs -f ctfd
  ```

#### 3. Why is the Launch button locked with "Challenge Solved"?
* This is a security and resource-efficiency feature. Once a participant submits the correct flag, the team's container instance for that challenge is stopped and removed to prevent botting or excessive load.

#### 4. Why does a challenge folder not appear in the Compose Directory dropdown?
* The folder must contain one of these files: `docker-compose.yml`, `docker-compose.yaml`, `compose.yml`, or `compose.yaml`.
* Folders with only a `Dockerfile`, or offline challenges with no service, are not listed.

#### 5. Why does launching a new container fail with a team limit error?
* Each team may run at most 3 containers at once by default. Destroy one of the listed running containers first, or change the limit with `COMPOSE_MAX_PER_TEAM` / `compose_max_per_team`.

#### 6. Why do teammates already see a running container they did not launch?
* Container instances are shared per team. The first member who launches the challenge creates the instance, and all other members see the same connection details and can submit the flag.

#### 7. How do I change the dynamic port allocation range?
* In Standalone mode: adjust the `min_port` and `max_port` arguments of `allocate_port()` in `CTFd/plugins/ctfd_compose/utils/docker_compose.py`.
* In Multi-Server mode: adjust `PORT_MIN` and `PORT_MAX` in `worker/.env` on Server B.

---

## 📄 License & Credits

* **Core Platform:** [CTFd](https://github.com/CTFd/CTFd), licensed under the Apache 2.0 license.
* **Dynamic Plugin & Platform Customization:** Developed by [Rizki Catur Maulana (@Rizzkiy)](https://github.com/Rizzkiy) with the SMKN 8 Malang family [SMKN 8 Malang](https://github.com/Rizzkiy).
* **Owl CTF Theme:** Visual and interface design licensed under the MIT license.
