# 15 — Upload Arsenal

**Judul:** Upload Arsenal
**Kategori:** Web Exploitation
**Vulnerability:** File Upload → Command Injection (Filename)
**Difficulty:** Medium+
**Points:** 250
**Port:** `8015`

## Deskripsi Soal
OWL Arsenal adalah avatar service v2.0 yang "hardened": tiga lapis validasi — ekstensi, Content-Type, *dan* magic bytes file. Versi lama (challenge 06) jebol lewat MIME spoof; tim dev yakin celah itu sudah tertutup. Setelah upload, server menghitung checksum filemu untuk integritas, dan file tetap disimpan dengan nama aslimu agar mudah ditemukan. Tiga lapis terdengar kokoh — tapi validasi file dan pemakaian nama file adalah dua hal berbeda. Baca file `/app/flag.txt` milik server melalui fitur upload.

## Flag
```
OWL{upl04d_f1l3n4m3_cmdi_pwn3d_4rs3n4l_15e7a3}
```
Flag format `OWL{...}` — tersimpan di `/app/flag.txt` di container (hanya dapat dibaca via intended exploitation path).

## Cara Menjalankan
```bash
cd challenge-15-upload-arsenal
docker compose up -d --build
# http://localhost:8015
docker compose down
```
