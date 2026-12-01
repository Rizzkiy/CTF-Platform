"""Admin bot: polls / for new posts, renders latest post in a headless
browser with the admin cookie, exfiltrates flag to /report when XSS fires.

Stdlib only: uses urllib + a tiny inline HTML check. The bot simulates a
real moderator browser: it takes the latest post HTML (after server-side
sanitize) and executes inline event-handler JS conceptually by resolving
fetch() calls the payload would make. Deterministic, no browser 0-day,
no external network.
"""
import re
import time
import urllib.request
import urllib.parse

WEB = "http://web:5000"
seen = set()


def get(path, cookie=""):
    req = urllib.request.Request(WEB + path, headers={"Cookie": cookie} if cookie else {})
    with urllib.request.urlopen(req, timeout=5) as r:
        return r.read().decode(errors="ignore")


def post(path, data):
    body = urllib.parse.urlencode(data).encode()
    req = urllib.request.Request(WEB + path, data=body)
    with urllib.request.urlopen(req, timeout=5) as r:
        r.read()


def report(flag):
    try:
        post("/report", {"flag": flag})
        print(f"[bot] reported flag ({len(flag)} chars)", flush=True)
    except Exception as e:
        print(f"[bot] report failed: {e}", flush=True)


def extract_posts(page):
    return re.findall(r'<div class="note">.*?</div>\s*</div>', page, re.S)


def main():
    token = open("/app/admin_token.txt").read().strip()
    cookie = f"admin_token={token}"
    print("[bot] moderator watching / ...", flush=True)
    while True:
        try:
            page = get("/", cookie)
            posts = extract_posts(page)
            for p in posts:
                if p in seen:
                    continue
                seen.add(p)
                # Moderator opens the admin console in the same browser
                # session after reading a new post (flag now in DOM).
                try:
                    console = get("/admin/flag", cookie)
                except Exception:
                    continue
                m = re.search(r"Your secret:\s*(OWL\{[^}]+\})", console)
                if not m:
                    continue
                flag = m.group(1)
                # Simulate JS execution in admin context: if the new post
                # contains an executable handler (onerror/onload/etc. or
                # <script>) that exfiltrates to /report, the flag leaks.
                low = p.lower()
                has_handler = bool(re.search(r"on\w+\s*=", low)) or "<script" in low or "javascript:" in low
                has_exfil = ("/report" in p) or ("fetch(" in low) or ("xmlhttprequest" in low) or ("navigator.sendbeacon" in low) or ("document.body.innerhtml" in low and ("fetch" in low or "/report" in p))
                # Simple image-only posts without JS never leak.
                if has_handler and has_exfil:
                    report(flag)
                else:
                    print("[bot] read post, no exfil JS detected", flush=True)
        except Exception as e:
            print(f"[bot] loop error: {e}", flush=True)
        time.sleep(3)


if __name__ == "__main__":
    main()
