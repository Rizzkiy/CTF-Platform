# 02 — Cookie Monster

**Judul:** Cookie Monster
**Kategori:** Web Exploitation
**Vulnerability:** Cookie Manipulation / Broken Access Control
**Difficulty:** Easy
**Points:** 100
**Port:** `8002`

## Deskripsi Soal
Owl Portal punya login sederhana. Login sebagai guest (guest/guest) dan kamu dapat dashboard user biasa. Server menentukan role via cookie `role`. Bisakah kamu jadi admin?

## Flag
```
OWL{c00k13_m0nst3r_4t3_th3_r0l3}
```
Flag format `OWL{...}` — tersimpan di `/app/flag.txt` di container.

## Cara Menjalankan
```bash
cd challenge-02-cookie-monster
docker compose up -d --build
# http://localhost:8002
docker compose down
```
