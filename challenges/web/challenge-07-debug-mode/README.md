# 07 — Debug Mode

**Judul:** Debug Mode
**Kategori:** Web Exploitation
**Vulnerability:** Information Disclosure (Debug Leak)
**Difficulty:** Easy
**Points:** 100
**Port:** `8007`

## Deskripsi Soal
OWL Notes adalah aplikasi notebook sederhana. Masukkan ID untuk melihat catatanmu. Aplikasi mengklaim error handling sudah hardened, tapi apa yang terjadi kalau kamu memberi input yang tidak diharapkan?

## Flag
```
OWL{d3bug_l34k_t0_h1dd3n_p4th_7f2e1a}
```
Flag format `OWL{...}` — tersimpan di `/app/flag.txt` di container.

## Cara Menjalankan
```bash
cd challenge-07-debug-mode
docker compose up -d --build
# http://localhost:8007
docker compose down
```
