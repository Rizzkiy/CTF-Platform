# 14 — Blind Alley

**Judul:** Blind Alley
**Kategori:** Web Exploitation
**Vulnerability:** Blind SQL Injection (Boolean-based)
**Difficulty:** Medium+
**Points:** 225
**Port:** `8014`

## Deskripsi Soal
OWL Shop adalah katalog produk. Pilih kategori, lihat hasilnya. Kadang filter menampilkan produk, kadang kosong — tanpa pesan error apa pun. Querynya dibangun dari inputmu, dan database-nya menyimpan lebih dari sekadar produk. Bisakah kamu bertanya pada database dengan pertanyaan ya-atau-tidak, lalu membaca jawabannya dari ada-tidaknya hasil? Temukan data tersembunyi di luar tabel `products` hanya dengan memperhatikan kapan filter menampilkan hasil dan kapan kosong.

## Flag
```
OWL{bl1nd_4ll3y_b00l34n_0r4cl3_pwn3d_14d5f9}
```
Flag format `OWL{...}` — tersimpan di tabel `secrets` database (di-seed dari `/app/flag.txt`, hanya dapat diekstrak via intended exploitation path).

## Cara Menjalankan
```bash
cd challenge-14-blind-alley
docker compose up -d --build
# http://localhost:8014
docker compose down
```
