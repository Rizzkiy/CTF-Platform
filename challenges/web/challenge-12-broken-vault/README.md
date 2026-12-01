# 12 — Broken Vault

**Judul:** Broken Vault
**Kategori:** Web Exploitation
**Vulnerability:** IDOR / Broken Access Control (Path Confusion)
**Difficulty:** Medium+
**Points:** 200
**Port:** `8012`

## Deskripsi Soal
OWL Vault menyimpan dokumen pribadi tiap pengguna. Login sebagai `guest` (`guest / guest123`), buka dokumenmu, dan perhatikan baik-baik bagaimana URL dokumen dibentuk. Vaultkeeper menyimpan memo pribadi. Server memeriksa bahwa kamu membuka "jalur milikmu" — tapi apakah server benar-benar memeriksa *dokumen* yang kamu buka? Baca memo pribadi milik vaultkeeper dan dapatkan flag di dalamnya.

## Flag
```
OWL{v4ult_p4th_c0nfus10n_1d0r_pwn3d_12b8e4}
```
Flag format `OWL{...}` — tersimpan di `/app/flag.txt` di container (di-embed ke dokumen vaultkeeper).

## Cara Menjalankan
```bash
cd challenge-12-broken-vault
docker compose up -d --build
# http://localhost:8012
docker compose down
```
