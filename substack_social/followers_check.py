#!/usr/bin/env python3
"""
followers_check.py — Pull recent followers and compare to the last post date.

Answers: "did my new followers come from the last post?"

Strategy:
  1. Fetch own user id.
  2. Fetch followers list (people who follow ME).
  3. Fetch most recent post(s) from mphinance.substack.com.
  4. Print followers in approximate join order (Substack returns them
     newest-first in subscriber-lists when sorted), and call out which ones
     joined AFTER the last post went live.

Substack's API does not expose per-follower attribution to a specific post,
so this is a timestamp-based proxy, not a hard attribution.
"""

import os
import sys
import datetime as dt
import requests

PUB = "mphinance.substack.com"
SUBSTACK = "substack.com"

SID = os.environ.get("SUBSTACK_SID", "")
if not SID:
    print("ERROR: SUBSTACK_SID not set", file=sys.stderr)
    sys.exit(1)

session = requests.Session()
session.cookies.set("substack.sid", SID, domain=".substack.com")
HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
    "Accept": "application/json",
}


def get_own_id() -> int:
    # Try user-setting first (works when it works)
    r = session.put(
        f"https://{SUBSTACK}/api/v1/user-setting",
        json={"type": "last_home_tab", "value_text": "inbox"},
        headers=HEADERS,
        timeout=15,
    )
    if r.status_code == 200:
        return r.json()["user_id"]

    # Fall back: pull byline id off the most recent draft
    r2 = session.get(
        f"https://{PUB}/api/v1/drafts?limit=1",
        headers=HEADERS,
        timeout=15,
    )
    if r2.status_code == 200:
        posts = r2.json()
        if isinstance(posts, dict):
            posts = posts.get("posts", [])
        if posts:
            bylines = posts[0].get("publishedBylines", [])
            if bylines:
                return bylines[0]["id"]

    # Last resort: archive (published posts)
    r3 = session.get(
        f"https://{PUB}/api/v1/archive?sort=new&limit=1",
        headers=HEADERS,
        timeout=15,
    )
    if r3.status_code == 200:
        posts = r3.json()
        if posts:
            bylines = posts[0].get("publishedBylines", [])
            if bylines:
                return bylines[0]["id"]

    raise RuntimeError("Could not determine own user id")


def try_subscriber_list(user_id: int, list_name: str):
    r = session.get(
        f"https://{PUB}/api/v1/user/{user_id}/subscriber-lists?lists={list_name}",
        headers=HEADERS,
        timeout=20,
    )
    print(f"[{list_name}] status={r.status_code}")
    if r.status_code != 200:
        print(f"  body: {r.text[:200]}")
        return None
    return r.json()


def get_recent_posts() -> list:
    r = session.get(
        f"https://{PUB}/api/v1/archive?sort=new&limit=5",
        headers=HEADERS,
        timeout=15,
    )
    r.raise_for_status()
    return r.json()


def main():
    uid = get_own_id()
    print(f"user_id = {uid}")
    print()

    # Try several plausible list names
    for name in ["followers", "subscribers", "free", "paid", "founding"]:
        data = try_subscriber_list(uid, name)
        if data:
            lists = data.get("subscriberLists", [])
            if lists and lists[0].get("groups"):
                users = lists[0]["groups"][0].get("users", [])
                print(f"  -> {len(users)} users in '{name}' list")
                # Dump a sample so we can see field shape
                if users:
                    sample = users[0]
                    print(f"  sample keys: {list(sample.keys())[:15]}")
        print()

    print("=" * 60)
    print("Recent posts:")
    posts = get_recent_posts()
    for p in posts[:5]:
        print(f"  {p.get('post_date')}  {p.get('title','')[:80]}")


if __name__ == "__main__":
    main()
