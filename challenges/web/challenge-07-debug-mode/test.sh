#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
PORT=8007
FLAG="OWL{d3bug_l34k_t0_h1dd3n_p4th_7f2e1a}"
BASE="http://127.0.0.1:$PORT"
echo "=== challenge-07-debug-mode ==="
docker compose up -d --build
for i in $(seq 1 30); do curl -sf $BASE/ >/dev/null && break || sleep 1; done
echo "[+] up"
if curl -sf $BASE/ | grep -q "$FLAG"; then echo "FAIL leaked on homepage"; exit 1; fi
# trigger error
BODY=$(curl -sf $BASE/note?id=abc)
echo "$BODY" | grep -q "_owl-internal-9f3a2/console" || { echo "FAIL debug not leaking path"; exit 1; }
echo "[+] debug leak OK"
if ! curl -sf $BASE/_owl-internal-9f3a2/console | grep -q "$FLAG"; then echo "FAIL flag not at hidden path"; exit 1; fi
echo "[PASS] flag obtained via debug"
docker compose down
