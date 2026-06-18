#!/usr/bin/env python3
"""Fetch a Substack draft by ID and dump its title/subtitle/body JSON."""
import os, sys, json, requests
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for line in (ROOT / "secrets.env").read_text(encoding="utf-8").splitlines():
    if line.startswith("SUBSTACK_SID="):
        os.environ["SUBSTACK_SID"] = line.split("=", 1)[1].strip()
        break

sid = os.environ["SUBSTACK_SID"]
s = requests.Session()
s.cookies.set("substack.sid", sid, domain=".substack.com")
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}

did = int(sys.argv[1]) if len(sys.argv) > 1 else 190896066
r = s.get(f"https://mphinance.substack.com/api/v1/drafts/{did}", headers=H, timeout=15)
if r.status_code != 200:
    print(f"status={r.status_code}: {r.text[:300]}")
    sys.exit(1)
data = r.json()

print(f"=== DRAFT {did} ===")
print(f"title:    {data.get('draft_title') or data.get('title')}")
print(f"subtitle: {data.get('draft_subtitle') or data.get('subtitle')}")
print(f"audience: {data.get('audience')}")
print(f"type:     {data.get('type')}")
print(f"is_published: {data.get('is_published')}")
print(f"post_date: {data.get('post_date')}")
print(f"updated:  {data.get('draft_updated_at') or data.get('updated_at')}")
print(f"slug:     {data.get('slug')}")
print()
print(f"BYLINES: {json.dumps(data.get('publishedBylines') or data.get('draft_bylines'), default=str)[:200]}")
print()
print("=== BODY (first 1500 chars of draft_body) ===")
body = data.get("draft_body", "")
if isinstance(body, str):
    print(body[:1500])
else:
    print(json.dumps(body)[:1500])
