# 09 — Template Me

**Judul:** Template Me
**Kategori:** Web Exploitation
**Vulnerability:** SSTI (Jinja2)
**Difficulty:** Medium
**Points:** 150
**Port:** `8009`

## Deskripsi Soal
OWL Greeting Card membuat kartu ucapan personal. Masukkan namamu dan server merender greeting dengan template engine Python yang populer. Seberapa jauh template itu akan memproses inputmu?

## Flag
```
OWL{sst1_fl4sk_j1nj4_pwn3d_9c4e7a}
```
Flag format `OWL{...}` — tersimpan di `/app/flag.txt` di container.

## Cara Menjalankan
```bash
cd challenge-09-template-me
docker compose up -d --build
# http://localhost:8009
docker compose down
```
