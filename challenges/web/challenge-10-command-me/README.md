# 10 — Command Me

**Judul:** Command Me
**Kategori:** Web Exploitation
**Vulnerability:** Command Injection
**Difficulty:** Medium
**Points:** 150
**Port:** `8010`

## Deskripsi Soal
OWL Network Tool adalah utilitas untuk mengecek apakah host reachable. Masukkan hostname/IP dan server akan menjalankan `ping` untukmu. Seberapa hati-hati server memperlakukan inputmu sebelum meneruskannya ke sistem?

## Flag
```
OWL{c0mm4nd_1nj3ct10n_pwn3d_3b5f2c}
```
Flag format `OWL{...}` — tersimpan di `/app/flag.txt` di container.

## Cara Menjalankan
```bash
cd challenge-10-command-me
docker compose up -d --build
# http://localhost:8010
docker compose down
```
