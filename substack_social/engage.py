#!/usr/bin/env python3
"""
engage.py — Catch-up like sweep across people Michael follows.

Reads SUBSTACK_SID from env. For each followed profile, fetches recent posts
and likes them with a heart reaction. Caps at MAX_LIKES to stay polite.

Mirrors substack_social/engage.ts but as a plain-Python script (the vendored
TS lib's dist/ is missing).
"""

import os
import sys
import json
import time
import datetime as dt
import urllib.parse
import requests

PUB = "mphinance.substack.com"
SUBSTACK = "substack.com"
WINDOW_DAYS = 14
MAX_LIKES = 200
SLEEP_BETWEEN = 0.4  # seconds between like calls — be a good citizen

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
    raise RuntimeError("Could not determine own user id")


def get_following(user_id: int) -> list:
    """Returns list of user-id dicts: [{'id': int}, ...]
    Uses /feed/following which returns just an array of IDs (and includes self).
    """
    r = session.get(
        f"https://{SUBSTACK}/api/v1/feed/following?limit=500",
        headers=HEADERS,
        timeout=20,
    )
    r.raise_for_status()
    ids = r.json()
    if not isinstance(ids, list):
        return []
    return [{"id": int(i), "handle": "?", "name": "?"} for i in ids if int(i) != user_id]


def get_recent_posts(profile_user_id: int, since: dt.datetime) -> list:
    try:
        r = session.get(
            f"https://{SUBSTACK}/api/v1/profile/posts?profile_user_id={profile_user_id}",
            headers=HEADERS,
            timeout=20,
        )
        r.raise_for_status()
    except Exception as e:
        print(f"  ! posts fetch failed: {e}", file=sys.stderr)
        return []
    posts = r.json().get("posts", [])
    recent = []
    for p in posts:
        post_date = p.get("post_date")
        if not post_date:
            continue
        try:
            pd = dt.datetime.fromisoformat(post_date.replace("Z", "+00:00"))
        except Exception:
            continue
        if pd.replace(tzinfo=None) > since:
            recent.append({"id": p["id"], "title": p.get("title", "Untitled"), "date": pd})
    return recent


def like_post(post_id: int) -> bool:
    try:
        r = session.post(
            f"https://{SUBSTACK}/api/v1/post/{post_id}/reaction",
            json={"reaction": "❤"},
            headers=HEADERS,
            timeout=15,
        )
        if r.status_code in (200, 201):
            return True
        # 409 / 400 sometimes mean already liked — treat as success-ish
        if r.status_code in (409, 400):
            return True
        print(f"  ! like {post_id} failed {r.status_code}: {r.text[:120]}", file=sys.stderr)
        return False
    except Exception as e:
        print(f"  ! like {post_id} exception: {e}", file=sys.stderr)
        return False


def main():
    print("Auth...")
    uid = get_own_id()
    print(f"  user_id = {uid}")

    print("Fetching following list...")
    following = get_following(uid)
    print(f"  follow {len(following)} profiles")

    since = dt.datetime.utcnow() - dt.timedelta(days=WINDOW_DAYS)
    liked = 0
    skipped = 0
    seen_posts = 0

    for prof in following:
        if liked >= MAX_LIKES:
            print(f"Hit MAX_LIKES={MAX_LIKES}, stopping.")
            break
        pid = prof.get("id")
        handle = prof.get("handle", "?")
        name = prof.get("name", handle)
        if not pid:
            continue
        recents = get_recent_posts(pid, since)
        if not recents:
            continue
        print(f"@{handle} ({name}): {len(recents)} recent post(s)")
        for post in recents:
            if liked >= MAX_LIKES:
                break
            seen_posts += 1
            ok = like_post(post["id"])
            if ok:
                liked += 1
                print(f"  heart  [{post['date'].date()}] {post['title'][:70]}")
            else:
                skipped += 1
            time.sleep(SLEEP_BETWEEN)

    print()
    print(f"Done. Liked: {liked}  Skipped: {skipped}  Posts seen: {seen_posts}")


if __name__ == "__main__":
    main()
