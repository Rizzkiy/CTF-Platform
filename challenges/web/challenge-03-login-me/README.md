# 03 — Login Me

**Judul:** Login Me
**Kategori:** Web Exploitation
**Vulnerability:** SQL Injection (Auth Bypass)
**Difficulty:** Easy
**Points:** 100
**Port:** `8003`

## Deskripsi Soal
Form login Owl menggunakan SQLite. Username & password langsung di-interpolasi ke query SQL tanpa sanitization. Bypass login sebagai admin untuk dapat flag.

## Flag
```
OWL{sql1nj3ct10n_g03_brrr_bypass}
```
Flag format `OWL{...}` — tersimpan di `/app/flag.txt` di container.

## Cara Menjalankan
```bash
cd challenge-03-login-me
docker compose up -d --build
# http://localhost:8003
docker compose down
```
