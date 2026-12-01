# 01 — Hidden Page

**Judul:** Hidden Page
**Kategori:** Web Exploitation
**Vulnerability:** Information Disclosure / Hidden Endpoint
**Difficulty:** Easy
**Points:** 100
**Port:** `8001`

## Deskripsi Soal
Selamat datang di Owl Corp — platform fiksi yang mengklaim super aman. Website terlihat normal (Home, About, Contact), tapi ada endpoint tersembunyi yang tidak di-link dari navigasi. Temukan endpoint itu untuk mendapatkan flag.

## Flag
```
OWL{h1dd3n_r3c0n_m4st3r_2024}
```
Flag format `OWL{...}` — tersimpan di `/app/flag.txt` di container.

## Cara Menjalankan
```bash
cd challenge-01-hidden-page
docker compose up -d --build
# http://localhost:8001
docker compose down
```
