# 🚩 CTF-Platform (CTFd Dynamic Platform)

[![Docker Compose](https://img.shields.io/badge/Docker%20Compose-Ready-blue?logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![CTFd Version](https://img.shields.io/badge/CTFd-v3.7+-red.svg?logo=ctfd&logoColor=white)](https://github.com/CTFd/CTFd)
[![Plugin](https://img.shields.io/badge/Plugin-CTFd--Compose-0db7ed.svg?logo=docker&logoColor=white)](CTFd/plugins/ctfd_compose)
[![Theme](https://img.shields.io/badge/Theme-Owl%20CTF-ff1a1a.svg?logo=firefoxbrowser&logoColor=white)](CTFd/themes/owl-ctf)
[![Nginx](https://img.shields.io/badge/Reverse%20Proxy-Nginx-009639.svg?logo=nginx&logoColor=white)](https://nginx.org/)
[![Database](https://img.shields.io/badge/Database-MariaDB%2010.11-003545.svg?logo=mariadb&logoColor=white)](https://mariadb.org/)
[![Cache](https://img.shields.io/badge/Cache-Redis%204-DC382D.svg?logo=redis&logoColor=white)](https://redis.io/)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache%202.0-green.svg)](LICENSE)

> **Solusi All-in-One CTF Platform siap pakai berbasis CTFd modern, dengan dynamic docker container multi-layanan (`docker-compose.yml`), arsitektur multi-server (Master-Worker), anti-cheat dynamic flag, serta integrasi tema premium Owl CTF.**

Platform ini dirancang khusus bagi penyelenggara kompetisi CTF (sekolah, universitas, komunitas, hingga skala korporat/nasional) yang menginginkan infrastruktur tantangan dinamis yang stabil, mudah dirawat, dan cepat di-deploy tanpa kerumitan Docker Swarm maupun FRP proxy.

---

## 📌 Daftar Isi
- [✨ Fitur Utama](#-fitur-utama)
- [🏗 Arsitektur Sistem](#-arsitektur-sistem)
  - [1. Mode Standalone (1 Server)](#1-mode-standalone-1-server)
  - [2. Mode Multi-Server Distributed (Master-Worker)](#2-mode-multi-server-distributed-master-worker)
- [🏁 Cara Menjalankan (Quick Start)](#-cara-menjalankan-quick-start)
  - [Pilihan A: Mode Standalone (Single Server)](#pilihan-a-mode-standalone-single-server)
  - [Pilihan B: Mode Multi-Server (Server A Master & Server B Worker)](#pilihan-b-mode-multi-server-server-a-master--server-b-worker)
- [📦 Panduan Membuat Soal Dynamic Docker](#-panduan-membuat-soal-dynamic-docker)
  - [1. Struktur Direktori Soal](#1-struktur-direktori-soal)
  - [2. Variabel Khusus: `${PORT}` dan `${FLAG}`](#2-variabel-khusus-port-dan-flag)
  - [3. Contoh Soal Web (HTTP)](#3-contoh-soal-web-http)
  - [4. Contoh Soal Pwn / Netcat (TCP)](#4-contoh-soal-pwn--netcat-tcp)
  - [5. Contoh Soal Kompleks Multi-Container (Web + DB)](#5-contoh-soal-kompleks-multi-container-web--db)
  - [6. Cara Registrasi Soal di Admin CTFd](#6-cara-registrasi-soal-di-admin-ctfd)
- [🛡️ Fitur Admin Dashboard (`/admin/compose`)](#️-fitur-admin-dashboard-admincompose)
- [🦉 Mengaktifkan Owl CTF Theme](#-mengaktifkan-owl-ctf-theme)
- [🧹 Pemeliharaan & Reset Total (Fresh Install)](#-pemeliharaan--reset-total-fresh-install)
- [❓ FAQ & Troubleshooting](#-faq--troubleshooting)
- [📄 Lisensi & Kredit](#-lisensi--kredit)

---

## ✨ Fitur Utama

### 🐳 1. Dynamic Multi-Container berbasis Docker Compose
* **Multi-Service Native:** Buat soal kompleks yang membutuhkan lebih dari satu kontainer (misalnya: Web + MySQL + Redis, atau Web + Bot Headless Chrome) cukup dengan satu file `docker-compose.yml`.
* **Tanpa Docker Swarm:** Berjalan langsung di Docker Engine standalone reguler, jauh lebih stabil dan bebas dari masalah *overlay network race condition*.
* **Direct Port Allocation:** Menggunakan pemetaan port host acak (default `30000–40000`) yang aman dan cepat tanpa overhead reverse proxy tambahan.

### 🌐 2. Dukungan Fleksibel: Standalone & Multi-Server (Master-Worker)
* **Mode Standalone:** Semua layanan (CTFd, Nginx, Database, Redis, dan seluruh kontainer peserta) berjalan di satu server. Sangat cocok untuk simulasi, workshop, atau event internal.
* **Mode Multi-Server (Master-Worker):** Web CTFd Master berada di Server A, sedangkan eksekusi kontainer soal berada di Server B (Worker Node) yang terisolasi. Komunikasi antar-server aman melalui REST API dengan autentikasi Bearer Token.

### 🚩 3. Dynamic Flag & Solved-State Protection
* **Flag Unik per Kontainer:** Setiap peserta mendapatkan flag yang berbeda secara otomatis melalui environment variable `${FLAG}`.
* **Verifikasi Otomatis:** Flag dicatat di database dan langsung divalidasi oleh sistem ketika peserta melakukan submit.
* **Solved Lock:** Ketika peserta berhasil men-solve soal, instance kontainer otomatis dikunci dari perpanjangan waktu atau restart baru demi menghemat pemakaian resource server.

### ⏱️ 4. Kontrol Peserta Lengkap
* **Launch & Countdown Timer:** Peserta dapat menyalakan instance soal dengan 1 klik, disertai widget hitung mundur sisa waktu secara realtime.
* **Renew Time:** Peserta dapat memperpanjang masa aktif kontainer sesuai batas maksimal yang ditentukan oleh admin.
* **Manual Destroy:** Peserta dapat mematikan dan membersihkan instance kontainer mereka sendiri kapan saja.

### 🧹 5. Auto-Cleanup Background Worker
* Layanan background worker otomatis memeriksa kontainer yang telah habis masa berlakunya (*expired*) dan mengeksekusi `docker compose down -v` secara bersih, termasuk membersihkan volume terkait.

### 🎛️ 6. Admin Management Dashboard Lengkap
* Monitoring seluruh kontainer yang sedang berjalan secara realtime di `/admin/compose`.
* Informasi detail: Akun pengguna, Soal terkait, Port host, Nilai Flag yang dihasilkan, dan sisa waktu aktif.
* Aksi instan: **Restart**, **Rebuild & Start**, dan **Force Destroy**.
* Deteksi otomatis struktur folder soal di direktori `challenges/`.
* Pengaturan konfigurasi Node Runner (Local vs Remote Worker) dan konfigurasi Host IP/Domain publik langsung dari antarmuka Web.

### 🎨 7. Bundled Owl CTF Theme Premium
* Dilengkapi tema kustom **Owl CTF** bertema *Dark Obsidian & Crimson Glassmorphism*, dirancang oleh SMKN 8 Malang bersama [@Rizzkiy](https://github.com/Rizzkiy).
* Lengkap dengan efek glitch typography, live countdown arena, animasi modern, filter kategori, sound FX, dan dukungan edisi khusus Halloween.

---

## 🏗 Arsitektur Sistem

### 1. Mode Standalone (1 Server)
Semua komponen CTFd dan instance tantangan berjalan pada mesin yang sama:
```
                     [ Peserta (Browser / Netcat) ]
                                   |
         +-------------------------+-------------------------+
         |                                                   |
         v (Port 80 / 8000)                                  v (Port 30000 - 40000)
    [ Nginx / CTFd ]                                   [ Host Docker Engine ]
         |                                                   |
         | (Mount /var/run/docker.sock)                      | (Isolated Containers)
         v                                                   v
   [ Plugin ctfd_compose ] ---- docker compose ----> [ Instance User A (web) ]
   (DB: MariaDB & Cache: Redis)                      [ Instance User B (pwn) ]
```

### 2. Mode Multi-Server Distributed (Master-Worker)
Web dashboard CTFd dipisahkan dari server penampung kontainer tantangan demi isolasi keamanan dan skalabilitas:
```
                     [ Peserta (Browser / Netcat) ]
                        /            \
         (Akses Web CTFd)             (Akses Layanan HTTP / Netcat)
               /                                \
              v                                  v
   +---------------------+            +---------------------+
   |   SERVER A (Master) |            |   SERVER B (Worker) |
   |---------------------|            |---------------------|
   | • Nginx (Port 80)   |            | • Docker Engine     |
   | • CTFd Web UI       | -- REST -> | • ctfd-compose-worker|
   | • Database MariaDB  |    API     |   (Port 8080)       |
   | • Redis Cache       | (Protected | • Folder challenges/|
   | • Plugin Compose    |   Token)   | • Dynamic Container |
   |   (Kirim Perintah)  |            |   (Port 30000-40000)|
   +---------------------+            +---------------------+
```

---

## 🏁 Cara Menjalankan (Quick Start)

### Pilihan A: Mode Standalone (Single Server)
Pilihan tercepat untuk menjalankan seluruh platform di satu server atau laptop pengujian:

1. **Prasyarat:**
   - Linux OS dengan **Docker Engine** dan **Docker Compose** terpasang.
   - User memiliki akses ke Docker socket (`/var/run/docker.sock`).

2. **Clone & Jalankan:**
   ```bash
   git clone https://github.com/Rizzkiy/CTF-Platform.git
   cd CTF-Platform

   # Bangun dan jalankan semua container
   docker compose up -d --build
   ```

3. **Akses CTFd:**
   - Buka browser ke: **`http://localhost`** atau `http://IP-SERVER-ANDA`.
   - Ikuti formulir wizard awal CTFd untuk membuat nama kompetisi dan akun Administrator.

---

### Pilihan B: Mode Multi-Server (Server A Master & Server B Worker)
Pilihan yang direkomendasikan untuk event produksi skala besar demi menjaga kestabilan dan keamanan server utama.

#### Tahap 1: Setup Server B (Challenge Server / Worker Node)
1. Salin folder `worker/` dan `challenges/` dari repositori ke Server B:
   ```bash
   mkdir -p /opt/ctfd-worker
   scp -r worker challenges user@IP_SERVER_B:/opt/ctfd-worker/
   ```
2. Di Server B, masuk ke folder worker dan buat file `.env`:
   ```bash
   cd /opt/ctfd-worker/worker
   cp .env.example .env
   nano .env
   ```
   Sesuaikan isinya:
   ```env
   WORKER_PORT=8080
   WORKER_TOKEN=buat_token_rahasia_panjang_disini_12345
   PUBLIC_HOST=chal.domainanda.com  # atau IP Public Server B
   PORT_MIN=30000
   PORT_MAX=40000
   CHALLENGES_DIR=/challenges
   ```
3. Jalankan worker di Server B:
   ```bash
   docker compose up -d --build
   ```
4. Pastikan worker aktif dengan memeriksa endpoint health:
   ```bash
   curl http://localhost:8080/api/health
   # Respon yang diharapkan: {"status": "healthy", ...}
   ```

#### Tahap 2: Setup Server A (CTFd Master)
1. Di Server A, jalankan CTFd:
   ```bash
   cd /path/ke/CTF-Platform
   docker compose up -d --build
   ```
2. Buka browser dan login sebagai Admin di Server A:
   - Navigasi ke menu **Compose** di navbar admin (`http://server-a/admin/compose`).
   - Cari kartu **Challenge Runner Node Configuration**.
   - Masukkan **Worker URL**: `http://IP_SERVER_B:8080`
   - Masukkan **Worker Secret Token**: Token rahasia yang sama dengan yang diisi di Server B.
   - Klik **Test Connection** (pastikan muncul notifikasi hijau *Connected successfully*).
   - Klik **Save Node Settings**.

3. **Selesai!** Mulai saat ini seluruh pembuatan, perpanjangan, dan penghapusan kontainer soal akan otomatis dialihkan ke Server B.

---

## 📦 Panduan Membuat Soal Dynamic Docker

### 1. Struktur Direktori Soal
Semua soal diletakkan di dalam direktori `challenges/`. Anda dapat mengelompokkannya ke dalam subkategori seperti `web/`, `pwn/`, `crypto/`, `reverse/`, dsb.:

```text
challenges/
├── web/
│   ├── challenge-01-hidden-page/
│   │   ├── docker-compose.yml
│   │   ├── Dockerfile
│   │   └── src/
│   └── web_auth_bypass/
│       ├── docker-compose.yml
│       ├── Dockerfile
│       └── app.py
├── pwn/
│   └── pwn_buffer_overflow/
│       ├── docker-compose.yml
│       ├── Dockerfile
│       └── chall
└── crypto/
    └── custom_oracle/
        └── docker-compose.yml
```

> 💡 **Deteksi Otomatis Subkategori:**
> Saat admin membuat tantangan baru, dropdown direktori di admin panel akan secara otomatis menampilkan subkategori bertingkat (`── WEB ──`, `── PWN ──`, dsb.) dan mengisi formulir konfigurasi secara otomatis dari isi file compose!

---

### 2. Variabel Khusus: `${PORT}` dan `${FLAG}`
Dalam file `docker-compose.yml`, gunakan variabel lingkungan standar berikut:
* **`${PORT}`**: Port dinamis di sisi host yang dialokasikan otomatis oleh CTFd (rentang 30000–40000).
* **`${FLAG}`**: Flag dinamis acak yang dibuat khusus untuk peserta yang menyalakan kontainer tersebut.

---

### 3. Contoh Soal Web (HTTP)
Contoh file `challenges/web/web_sample/docker-compose.yml`:
```yaml
services:
  web:
    build: .
    ports:
      - "${PORT}:80"
    environment:
      - FLAG=${FLAG}
    restart: unless-stopped
```

Di dalam kode aplikasi Web Anda (PHP/Python/Node.js), cukup baca environment variable `FLAG`:
```python
# Contoh Python Flask
import os
FLAG = os.environ.get("FLAG", "CTF{default_local_flag}")
```

---

### 4. Contoh Soal Pwn / Netcat (TCP)
Contoh file `challenges/pwn/pwn_sample/docker-compose.yml`:
```yaml
services:
  chall:
    build: .
    ports:
      - "${PORT}:1337"
    environment:
      - FLAG=${FLAG}
    restart: unless-stopped
```

Peserta nantinya akan menerima petunjuk koneksi langsung berupa:
```bash
nc <host> <port>
```

---

### 5. Contoh Soal Kompleks Multi-Container (Web + DB)
Inilah keunggulan utama arsitektur `docker compose` dibanding platform single-container lawas. Anda bisa men-deploy arsitektur multi-service lengkap:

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

### 6. Cara Registrasi Soal di Admin CTFd
1. Masuk ke **Admin Panel** CTFd.
2. Buka menu **Challenges** lalu klik tombol **+ Create Challenge**.
3. Pada pilihan tipe challenge, pilih **`compose`**.
4. Lengkapi form yang disediakan:
   * **Name**: Nama tantangan (contoh: *Dragonfly Marketplace*).
   * **Category**: Kategori tantangan (Web / Pwn / Crypto / Forensics).
   * **Compose Directory**: Pilih direktori soal dari dropdown (contoh: `web/challenge-01-hidden-page`).
   * **Service Port**: Port internal kontainer yang diekspos (misal `80` untuk Web, `1337` untuk Pwn).
   * **Connection Protocol**: Pilih `HTTP` (link web) atau `Direct / Netcat` (`nc host port`).
   * **Container Lifetime**: Batas waktu aktif kontainer dalam detik (default `1200` = 20 menit).
   * **Max Extensions**: Batas maksimal peserta boleh memperpanjang waktu (default `3` kali).
   * **Dynamic Flag per Container**: Centang opsi ini agar setiap instance memiliki flag yang berbeda.
   * **Dynamic Flag Template**: Pola flag yang akan di-generate, misalnya `CTF{compose_{token}}`.
5. Klik **Create** dan ubah status tantangan menjadi **Visible**.
6. Peserta sekarang dapat membuka soal dan mengklik tombol **🚀 Launch Instance**.

---

## 🛡️ Fitur Admin Dashboard (`/admin/compose`)

Akses menu **Compose Containers** di bilah navigasi admin untuk mengakses control room infrastruktur:
* 📊 **Statistik Realtime:** Jumlah kontainer aktif, daftar folder soal terdeteksi, dan status runner node.
* 📋 **Tabel Kontainer Aktif:**
  * Menampilkan user/tim pemilik, nama soal, path compose, port host yang dipetakan, nilai flag yang aktif, dan sisa waktu durasi.
  * 🔄 **Restart:** Memulai ulang kontainer (`docker compose restart`).
  * 🔨 **Rebuild & Start:** Membangun ulang image dari source code dan menjalankannya kembali (`docker compose up -d --build`).
  * 🗑 **Force Destroy:** Mematikan dan membersihkan instance seketika (`docker compose down -v`).
* ⚙️ **Public Host Configuration:** Menentukan IP/Domain publik yang ditampilkan ke peserta saat kontainer berhasil di-deploy.
* 🌐 **Runner Node Configuration:** Beralih antara mode *Local Docker* dan *Remote Worker Node* kapan pun tanpa perlu restart service CTFd.

---

## 🦉 Mengaktifkan Owl CTF Theme

Platform ini telah menyertakan tema kustom resmi **Owl CTF** dan **Owl CTF Halloween Edition**:
1. Masuk ke **Admin Panel** CTFd.
2. Klik menu **Config** -> **Theme**.
3. Pada dropdown **Theme**, pilih:
   * **`owl-ctf`**: Tema standar *Dark Obsidian & Crimson Glassmorphism*.
   * **`owl-ctf-halloween`**: Edisi khusus bertema labu dan kelelawar bernuansa gelap.
4. Klik **Update**.
5. Muat ulang halaman beranda untuk menikmati tampilan visual arena hacking yang imersif!

---

## 🧹 Pemeliharaan & Reset Total (Fresh Install)

Jika Anda selesai menyelenggarakan suatu event dan ingin membersihkan seluruh data (database kompetisi, akun user, upload file, cache Redis, dan kontainer yang masih berjalan) untuk memulai event baru:

```bash
# Jalankan script pembersih
./reset.sh

# Bangun kembali sistem baru
docker compose up -d --build
```

> ⚠️ **Perhatian:** Skrip `./reset.sh` akan menghapus folder `.data/` dan file `.ctfd_secret_key`. Pastikan Anda telah membuat backup jika data kompetisi sebelumnya masih dibutuhkan!

---

## ❓ FAQ & Troubleshooting

#### 1. Peserta tidak dapat membuka link soal (Connection Refused / Timeout)
* Pastikan firewall atau *Security Group* VPS Anda telah membuka rentang port publik **`30000–40000`** (TCP).
* Pastikan konfigurasi **Public Host** di `/admin/compose` atau environment variable `COMPOSE_HOST` telah mengarah ke IP publik atau domain server yang tepat, bukan `127.0.0.1` atau `localhost`.

#### 2. Kontainer tidak otomatis terhapus saat waktu habis
* Layanan background cleanup berjalan setiap interval 30 detik. Tunggu sejenak atau periksa log kontainer CTFd:
  ```bash
  docker compose logs -f ctfd
  ```

#### 3. Kenapa tombol Launch terkunci dengan keterangan "Challenge Solved"?
* Ini adalah fitur keamanan dan efisiensi resource. Begitu peserta berhasil mengumpulkan flag yang benar (solve), instance kontainer soal tersebut akan terkunci untuk mencegah botting atau eksploitasi beban berlebih.

#### 4. Bagaimana cara mengubah rentang alokasi port dinamis?
* Di mode Standalone: Anda dapat menyesuaikan rentang port di `CTFd/plugins/ctfd_compose/utils/docker_compose.py` (`PORT_MIN` dan `PORT_MAX`).
* Di mode Multi-Server: Sesuaikan nilai `PORT_MIN` dan `PORT_MAX` pada file `worker/.env` di Server B.

---

## 📄 Lisensi & Kredit

* **Core Platform:** [CTFd](https://github.com/CTFd/CTFd) berlisensi di bawah lisensi Apache 2.0.
* **Dynamic Plugin & Platform Customization:** Dikembangkan oleh [Rizki Catur Maulana (@Rizzkiy)](https://github.com/Rizzkiy) bersama keluarga besar [SMKN 8 Malang](https://github.com/Rizzkiy).
* **Owl CTF Theme:** Desain visual dan antarmuka berlisensi di bawah lisensi MIT.
