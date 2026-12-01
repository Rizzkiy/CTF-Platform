# 05 — My Profile

**Judul:** My Profile
**Kategori:** Web Exploitation
**Vulnerability:** IDOR / Broken Access Control
**Difficulty:** Easy
**Points:** 100
**Port:** `8005`

## Deskripsi Soal
Setelah login sebagai guest (guest/guest), buka profile di `/profile?id=1`. Backend tidak cek kepemilikan — cukup ganti parameter `id` untuk melihat profile user lain. Flag ada di profile admin (id=3).

## Flag
```
OWL{1d0r_br0k3n_4cc3ss_c0ntr0l}
```
Flag format `OWL{...}` — tersimpan di `/app/flag.txt` di container.

## Cara Menjalankan
```bash
cd challenge-05-my-profile
docker compose up -d --build
# http://localhost:8005
docker compose down
```
