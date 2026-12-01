# 13 — Echo Chamber

**Judul:** Echo Chamber
**Kategori:** Web Exploitation
**Vulnerability:** Stored XSS (Admin Bot)
**Difficulty:** Medium+
**Points:** 225
**Port:** `8013`

## Deskripsi Soal
OWL Board adalah papan feedback. Tulis pesanmu — HTML dasar seperti `<b>`, `<i>` dan `<a>` diizinkan, sisanya difilter. Seorang moderator membaca setiap post baru tak lama setelah dikirim, langsung dari browsernya yang sedang login, dan ia menyimpan sebuah rahasia di halaman konsolnya. Bisakah suaramu menggema sampai ke sesi miliknya? Curi flag dari sesi moderator melalui post yang kamu simpan — flag yang berhasil dicuri terkirim ke endpoint `/report`.

## Flag
```
OWL{st0r3d_xss_b0t_pwn3d_3ch0_ch4mb3r_13c9d1}
```
Flag format `OWL{...}` — tersimpan di `/app/flag.txt` di container (hanya dapat dibaca dari konteks admin via intended exploitation path).

## Cara Menjalankan
```bash
cd challenge-13-echo-chamber
docker compose up -d --build
# http://localhost:8013
docker compose down
```
