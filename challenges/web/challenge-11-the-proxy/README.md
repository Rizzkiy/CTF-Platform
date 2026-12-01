# 11 — The Proxy

**Judul:** The Proxy
**Kategori:** Web Exploitation
**Vulnerability:** SSRF Filter Bypass (Redirect Chain)
**Difficulty:** Medium+
**Points:** 200
**Port:** `8011`

## Deskripsi Soal
OWL Proxy adalah layanan preview tautan. Tempel URL apa pun dan server akan mengambilkannya untukmu — hasilnya mengikuti redirect secara otomatis. Tim keamanan sudah memblokir host internal dan metadata cloud, plus menyediakan relay tautan (`/jump`) agar pengguna bisa berbagi tautan pendek. Bisakah kamu mencari tahu apa yang sebenarnya bisa dijangkau server? Dapatkan flag dari layanan internal yang tidak ter-expose ke host.

## Flag
```
OWL{ssrf_r3d1r3ct_ch41n_pr0xy_pwn3d_11a7c2}
```
Flag format `OWL{...}` — tersimpan di `/app/flag.txt` di container internal (hanya dapat diakses via intended exploitation path).

## Cara Menjalankan
```bash
cd challenge-11-the-proxy
docker compose up -d --build
# http://localhost:8011
docker compose down
```
