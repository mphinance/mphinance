"""
One-off helper to verify the SUBSTACK_SID works and pull recent posts + drafts
into local text files so Claude can read the user's voice.

Run from repo root:
    python substack_social/voice_intake.py

Outputs to substack_social/_voice_intake/ (gitignored via .env* pattern only if
named .env — this folder is NOT auto-ignored, treat as scratch).
"""

import html
import os
import re
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except AttributeError:
    pass

REPO_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(REPO_ROOT / ".env")

SID = os.environ.get("SUBSTACK_SID")
PUB_HOST = os.environ.get("SUBSTACK_HOSTNAME", "mphinance.substack.com")

if not SID:
    print("ERROR: SUBSTACK_SID not set in .env", file=sys.stderr)
    sys.exit(1)

HEADERS = {
    "Cookie": f"substack.sid={SID}",
    "Accept": "application/json",
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
        "(KHTML, like Gecko) Version/26.2 Safari/605.1.15"
    ),
}

OUT = REPO_ROOT / "substack_social" / "_voice_intake"
OUT.mkdir(exist_ok=True)


def get(url: str):
    r = requests.get(url, headers=HEADERS, timeout=30)
    return r


def strip_html(s: str) -> str:
    s = re.sub(r"<br\s*/?>", "\n", s)
    s = re.sub(r"</p>", "\n\n", s)
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    return re.sub(r"\n{3,}", "\n\n", s).strip()


def main() -> int:
    # 1. Connectivity check (also returns slug)
    print("[1] Connectivity check (handle/options)...")
    r = get("https://substack.com/api/v1/handle/options")
    if r.status_code != 200:
        print(f"  FAIL status={r.status_code} body={r.text[:200]}", file=sys.stderr)
        return 1
    data = r.json()
    handles = data.get("potentialHandles", [])
    existing = next((h for h in handles if h.get("type") == "existing"), None)
    if not existing:
        print(f"  No existing handle found. Raw: {data}", file=sys.stderr)
        return 1
    slug = existing["handle"]
    print(f"  OK slug={slug!r}")

    # 2. Full profile (user_id)
    print(f"[2] Profile for slug={slug}...")
    r = get(f"https://substack.com/api/v1/user/{slug}/public_profile")
    if r.status_code != 200:
        print(f"  FAIL status={r.status_code}", file=sys.stderr)
        return 1
    profile = r.json()
    user_id = profile.get("id")
    print(
        f"  user_id={user_id}  name={profile.get('name')!r}  "
        f"primary_pub={profile.get('primaryPublication', {}).get('subdomain')!r}"
    )

    # 3. Recent published posts
    print(f"[3] Published posts for user_id={user_id}...")
    r = get(f"https://substack.com/api/v1/profile/posts?profile_user_id={user_id}&limit=20")
    if r.status_code != 200:
        print(f"  FAIL status={r.status_code}", file=sys.stderr)
        return 1
    posts = r.json().get("posts", [])
    print(f"  Got {len(posts)} posts. Most recent 10 titles:")
    for p in posts[:10]:
        print(f"    - [{p.get('id')}] {p.get('title')!r} ({p.get('post_date', '')[:10]})")

    # 4. Drafts (publication-side endpoint, may 401/403 if SID lacks write scope)
    print(f"[4] Drafts on {PUB_HOST}...")
    r = get(f"https://{PUB_HOST}/api/v1/drafts")
    print(f"  status={r.status_code}")
    drafts = []
    if r.status_code == 200:
        try:
            payload = r.json()
            drafts = payload if isinstance(payload, list) else payload.get("drafts", [])
            print(f"  {len(drafts)} drafts:")
            for d in drafts[:10]:
                title = d.get("draft_title") or d.get("title") or "(untitled)"
                print(f"    - [{d.get('id')}] {title!r} updated={d.get('draft_updated_at', '')[:10]}")
        except Exception as e:
            print(f"  Parse error: {e}; first 300 chars: {r.text[:300]}")
    else:
        print(f"  body: {r.text[:300]}")

    # 5. Fetch full body for the 5 most recent posts
    print(f"[5] Fetching full body for {min(5, len(posts))} most recent posts...")
    for p in posts[:5]:
        pid = p.get("id")
        title = p.get("title", "(untitled)")
        r = get(f"https://substack.com/api/v1/posts/by-id/{pid}")
        if r.status_code != 200:
            print(f"  [{pid}] {title!r} FAIL status={r.status_code}")
            continue
        body = r.json().get("post", {})
        body_html = body.get("body_html") or ""
        body_text = strip_html(body_html)
        slug_safe = re.sub(r"[^A-Za-z0-9._-]+", "_", title)[:60]
        fname = OUT / f"post_{pid}_{slug_safe}.md"
        fname.write_text(
            f"# {title}\n\n"
            f"_post_id: {pid}  date: {p.get('post_date','')[:10]}  "
            f"subtitle: {body.get('subtitle','')}_\n\n"
            f"{body_text}\n",
            encoding="utf-8",
        )
        print(f"  wrote {fname.name} ({len(body_text)} chars)")

    # 6. Same for drafts (if any)
    if drafts:
        print(f"[6] Saving drafts ({min(5, len(drafts))})...")
        for d in drafts[:5]:
            did = d.get("id")
            title = d.get("draft_title") or d.get("title") or "untitled"
            body_html = d.get("draft_body") or d.get("body_html") or ""
            body_text = strip_html(body_html) if body_html else "(no body content in list response)"
            slug_safe = re.sub(r"[^A-Za-z0-9._-]+", "_", title)[:60]
            fname = OUT / f"draft_{did}_{slug_safe}.md"
            fname.write_text(
                f"# DRAFT: {title}\n\n"
                f"_draft_id: {did}  updated: {d.get('draft_updated_at','')[:10]}_\n\n"
                f"{body_text}\n",
                encoding="utf-8",
            )
            print(f"  wrote {fname.name} ({len(body_text)} chars)")

    print(f"\nDone. Output: {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
