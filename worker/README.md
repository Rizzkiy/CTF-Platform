# ⚡ CTFd-Compose Remote Worker Node (Server B)

Worker Node adalah service ringan yang berjalan di **Server B (Challenge Server)** untuk menjalankan dan mengelola kontainer soal secara terisolasi dari Server Utama (CTFd Master).

---

## 🚀 Panduan Setup di Server B (Challenge Server)

### 1. Prasyarat
- Server B terpasang **Docker** dan **Docker Compose**.
- Port `8080` (API Worker) dapat diakses oleh Server A (CTFd Master).
- Port rentang `30000–40000` (port kontainer peserta) terbuka ke publik/peserta.

### 2. Copy Folder Soal & Worker ke Server B
Di Server B, siapkan struktur folder:
```text
/opt/ctfd-worker/
├── challenges/          <-- Folder semua soal (web/, pwn/, dll.)
└── worker/              <-- Folder service worker ini
    ├── Dockerfile
    ├── docker-compose.yml
    ├── server.py
    └── .env
```

### 3. Konfigurasi `.env`
Di dalam folder `worker/`, buat file `.env` (atau copy dari `.env.example`):
```bash
cp .env.example .env
nano .env
```
Isi dengan:
```env
WORKER_PORT=8080
WORKER_TOKEN=token_rahasia_anda_disini
PUBLIC_HOST=chal.domainanda.com   # atau IP Public Server B
```

### 4. Jalankan Worker di Server B
```bash
cd /opt/ctfd-worker/worker
docker compose up -d --build
```

Cek apakah worker sudah aktif:
```bash
curl http://localhost:8080/api/health
```
Harus mengembalikan respon: `{"status": "healthy", ...}`.

---

## 🔗 Hubungkan ke Server A (CTFd Master)

1. Buka browser ke **Admin Panel CTFd** di Server A.
2. Buka menu **Compose** (`/admin/compose`).
3. Pada kartu **Remote Worker Node Configuration**:
   - Masukkan **Worker URL**: `http://IP_SERVER_B:8080` (atau domain worker Anda).
   - Masukkan **Worker Secret Token**: `token_rahasia_anda_disini`.
   - Klik **Test Connection** (pastikan muncul tanda hijau *"Connected successfully"*).
   - Klik **Save Node Settings**.

Selesai! Sekarang semua soal akan otomatis di-build, dijalankan, dan dihentikan di Server B, sementara Server A tetap aman dan ringan.
