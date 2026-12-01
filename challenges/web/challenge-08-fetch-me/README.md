# 08 — Fetch Me

**Judul:** Fetch Me
**Kategori:** Web Exploitation
**Vulnerability:** SSRF (Internal Service)
**Difficulty:** Medium
**Points:** 125
**Port:** `8008`

## Deskripsi Soal
OWL Fetcher adalah layanan preview URL. Masukkan URL apa saja dan server akan mengambilkannya untukmu. Apakah server membatasi apa yang bisa ia ambil? Jelajahi jaringan internal yang tidak bisa kamu akses langsung dari browser.

## Flag
```
OWL{ssrf_t0_1nt3rn4l_s3rv1c3_f3tch3d_4a1c9e}
```
Flag format `OWL{...}` — tersimpan di `/app/flag.txt` di container.

## Cara Menjalankan
```bash
cd challenge-08-fetch-me
docker compose up -d --build
# http://localhost:8008
docker compose down
```
