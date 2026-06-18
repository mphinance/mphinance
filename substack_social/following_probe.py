#!/usr/bin/env python3
"""Quick: try several hosts/paths for the following list."""
import os, sys, requests, json

SID = os.environ["SUBSTACK_SID"]
session = requests.Session()
session.cookies.set("substack.sid", SID, domain=".substack.com")
H = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36",
    "Accept": "application/json",
    "Content-Type": "application/json",
    "Referer": "https://substack.com/",
    "Origin": "https://substack.com",
}
UID = 108093971

candidates = [
    f"https://substack.com/api/v1/notifications?limit=50",
    f"https://substack.com/api/v1/reader/notifications?limit=50",
    f"https://substack.com/api/v1/me/notifications?limit=50",
    f"https://substack.com/api/v1/inbox?limit=50",
    f"https://mphinance.substack.com/api/v1/notifications?limit=50",
    f"https://mphinance.substack.com/api/v1/user/{UID}/follows?direction=incoming&limit=20",
]
for url in candidates:
    try:
        r = session.get(url, headers=H, timeout=15)
        body = r.text
        snippet = body[:160].replace("\n", " ")
        print(f"{r.status_code}  {url}")
        print(f"     {snippet}")
        print()
    except Exception as e:
        print(f"ERR  {url}: {e}")
