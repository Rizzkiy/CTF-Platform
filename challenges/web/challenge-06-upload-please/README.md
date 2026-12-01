# 06 — Upload Please

**Judul:** Upload Please
**Kategori:** Web Exploitation
**Vulnerability:** File Upload Bypass (MIME spoof)
**Difficulty:** Easy
**Points:** 100
**Port:** `8006`

## Deskripsi Soal
OWL Corp membuka layanan upload avatar. Hanya file gambar yang diperbolehkan — frontend membatasi `image/*` dan server mengklaim validasi ketat. Temukan cara agar file yang kamu upload bisa dieksekusi/disajikan kembali untuk mendapatkan flag.

## Flag
```
OWL{upl04d_byp4ss_m1m3_sp00f_6a8b9c}
```
Flag format `OWL{...}` — tersimpan di `/app/flag.txt` di container.

## Cara Menjalankan
```bash
cd challenge-06-upload-please
docker compose up -d --build
# http://localhost:8006
docker compose down
```
