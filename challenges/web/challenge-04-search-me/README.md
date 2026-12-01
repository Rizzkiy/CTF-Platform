# 04 — Search Me

**Judul:** Search Me
**Kategori:** Web Exploitation
**Vulnerability:** Reflected XSS
**Difficulty:** Easy
**Points:** 100
**Port:** `8004`

## Deskripsi Soal
Owl Search punya fitur pencarian: `/search?q=hello` menampilkan 'Search result for: hello'. Input direfleksikan tanpa escaping. Buktikan XSS dengan payload `<script>alert(1)</script>`.

## Flag
```
OWL{r3fl3ct3d_xss_g0t_pwn3d}
```
Flag format `OWL{...}` — tersimpan di `/app/flag.txt` di container.

## Cara Menjalankan
```bash
cd challenge-04-search-me
docker compose up -d --build
# http://localhost:8004
docker compose down
```
