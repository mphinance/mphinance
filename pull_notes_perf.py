#!/usr/bin/env python3
"""
pull_notes_perf.py — Weekly Notes performance snapshot for @mphinance.

Pulls own Notes from the last N days with hearts, comments, restacks.
Writes JSON to substack_social/data/notes_perf/<YYYY-Www>.json.

v0: visibility only. UTM-tagging + click-attribution join is the next step.

Usage:
    python3 pull_notes_perf.py            # last 7 days
    python3 pull_notes_perf.py --days 30  # last 30 days

Requires: secrets.env with SUBSTACK_SID, SUBSTACK_PUB_URL
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import requests

PROJECT_ROOT = Path(__file__).resolve().parent
OUT_DIR = PROJECT_ROOT / "substack_social" / "data" / "notes_perf"


def load_secrets() -> dict[str, str]:
    secrets: dict[str, str] = {}
    env_path = PROJECT_ROOT / "secrets.env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                secrets[k] = v.strip('"').strip("'")
    return secrets


def make_session(sid: str) -> requests.Session:
    s = requests.Session()
    s.cookies.set("substack.sid", sid, domain=".substack.com")
    s.headers.update({
        "User-Agent": "Mozilla/5.0 mphinance/pull_notes_perf",
        "Accept": "application/json",
    })
    return s


def get_user_id(session: requests.Session, pub: str) -> tuple[int, str]:
    # Two-step auth, mirrors substack-api's ProfileService.getOwnProfile():
    #   1. /handle/options → returns potential handles, take the "existing" one
    #   2. /user/{slug}/public_profile → returns full profile with id
    r = session.get("https://substack.com/api/v1/handle/options", timeout=20)
    r.raise_for_status()
    handles = r.json().get("potentialHandles") or []
    existing = next((h for h in handles if h.get("type") == "existing"), None)
    if not existing:
        raise RuntimeError(f"No existing handle in {handles!r}")
    slug = existing["handle"]
    r2 = session.get(f"https://substack.com/api/v1/user/{slug}/public_profile", timeout=20)
    r2.raise_for_status()
    profile = r2.json()
    return int(profile["id"]), profile.get("name") or slug


def fetch_own_notes(session: requests.Session, user_id: int, days_back: int) -> list[dict]:
    cutoff = datetime.now(timezone.utc) - timedelta(days=days_back)
    items: list[dict] = []
    cursor: str | None = None
    while True:
        url = f"https://substack.com/api/v1/reader/feed/profile/{user_id}?types=note"
        if cursor:
            url += f"&cursor={cursor}"
        r = session.get(url, timeout=20)
        r.raise_for_status()
        payload = r.json()
        batch = payload.get("items", [])
        items.extend(batch)
        oldest_ts = (batch[-1].get("context", {}) or {}).get("timestamp") if batch else None
        if oldest_ts:
            try:
                if datetime.fromisoformat(oldest_ts.replace("Z", "+00:00")) < cutoff:
                    break
            except ValueError:
                pass
        next_cursor = payload.get("nextCursor")
        if not next_cursor:
            break
        cursor = next_cursor

    # Filter to own + within cutoff. Restacks of others get filtered out.
    own: list[dict] = []
    for n in items:
        ts = (n.get("context", {}) or {}).get("timestamp")
        if not ts:
            continue
        try:
            posted_at = datetime.fromisoformat(ts.replace("Z", "+00:00"))
        except ValueError:
            continue
        if posted_at < cutoff:
            continue
        users = (n.get("context", {}) or {}).get("users") or []
        if not any(int(u.get("id", -1)) == user_id for u in users):
            continue
        own.append(n)
    return own


def to_row(n: dict, user_id: int) -> dict | None:
    c = n.get("comment") or {}
    ts = (n.get("context") or {}).get("timestamp")
    if not c or not ts:
        return None
    body = c.get("body") or ""
    return {
        "note_id": c.get("id"),
        "posted_at": ts,
        "body": body,
        "body_len": len(body),
        "hearts": c.get("reaction_count") or 0,
        "comments": c.get("children_count") or 0,
        "restacks": c.get("restack_count") or c.get("restacks") or 0,
        "url": f"https://substack.com/profile/{user_id}/note/c-{c.get('id')}",
    }


def iso_week(dt: datetime) -> str:
    y, w, _ = dt.isocalendar()
    return f"{y}-W{w:02d}"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--days", type=int, default=7)
    args = ap.parse_args()

    secrets = load_secrets()
    sid = secrets.get("SUBSTACK_SID")
    pub = secrets.get("SUBSTACK_PUB_URL", "mphinance.substack.com")
    if not sid:
        print("ERR: SUBSTACK_SID not in secrets.env", file=sys.stderr)
        return 1

    session = make_session(sid)
    try:
        user_id, name = get_user_id(session, pub)
    except requests.HTTPError as e:
        print(f"ERR: auth failed ({e}). Refresh SID.", file=sys.stderr)
        return 1
    print(f"Authenticated as {name} (id={user_id})")

    raw = fetch_own_notes(session, user_id, args.days)
    rows = [r for r in (to_row(n, user_id) for n in raw) if r]
    rows.sort(key=lambda r: r["posted_at"], reverse=True)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    out_path = OUT_DIR / f"{iso_week(datetime.now(timezone.utc))}.json"
    out_path.write_text(json.dumps({
        "pulled_at": datetime.now(timezone.utc).isoformat(),
        "user_id": user_id,
        "days_back": args.days,
        "n_notes": len(rows),
        "notes": rows,
    }, indent=2))
    print(f"Wrote {len(rows)} notes to {out_path}")

    if rows:
        print("\nTop 5 by hearts:")
        for i, r in enumerate(sorted(rows, key=lambda x: x["hearts"], reverse=True)[:5], 1):
            preview = " ".join((r["body"] or "")[:80].split())
            print(f"  {i}. {r['hearts']:>3}h / {r['comments']:>2}c / {r['restacks']:>2}r  {preview}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
