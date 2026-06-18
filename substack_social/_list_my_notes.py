"""Quick: list my own recent Notes so I can find duplicates to delete."""
import os
import sys
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
SECRETS = ROOT / "secrets.env"
if SECRETS.exists():
    for line in SECRETS.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, _, v = line.partition("=")
        os.environ.setdefault(k.strip(), v.strip())

SID = os.environ["SUBSTACK_SID"]
PUB = os.environ.get("SUBSTACK_HOSTNAME", "mphinance.substack.com")

s = requests.Session()
s.cookies.set("substack.sid", SID, domain=".substack.com")
H = {"Accept": "application/json", "User-Agent": "Mozilla/5.0"}

# substack profile-by-handle to get user id (try via own-profile-equivalent endpoint)
me = s.get(f"https://substack.com/api/v1/subscription", headers=H, timeout=15)
print("subscription status:", me.status_code, file=sys.stderr)
print(me.text[:500], file=sys.stderr)
print(file=sys.stderr)

# Try the notes feed (user/profile route)
r = s.get(f"https://substack.com/api/v1/reader/feed/profile/self?limit=10", headers=H, timeout=15)
print("self feed status:", r.status_code, file=sys.stderr)
if r.status_code == 200:
    data = r.json()
    items = data.get("items", data) if isinstance(data, dict) else data
    print(f"got {len(items) if hasattr(items, '__len__') else '?'} items", file=sys.stderr)
    for it in (items if isinstance(items, list) else [])[:10]:
        cid = it.get("id") or it.get("comment", {}).get("id")
        date = it.get("date") or it.get("comment", {}).get("date")
        body = (it.get("body") or it.get("comment", {}).get("body") or "")[:80]
        print(f"  {date}  id={cid}  body={body!r}")
else:
    print(r.text[:400], file=sys.stderr)
