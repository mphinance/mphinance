#!/usr/bin/env python3
"""
update_substack_draft.py — Update an EXISTING Substack draft in place.

Companion to draft_to_substack.py, which only ever POSTs (creating a new draft
every run). This script PUTs to /api/v1/drafts/<id> so you can iterate on a draft
without spawning duplicates. Reuses draft_to_substack's parsing / image-upload /
ProseMirror conversion so output is identical.

Usage:
    python3 update_substack_draft.py <slug> <draft_id>
    python3 update_substack_draft.py <slug> <draft_id> --dry-run
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import requests

import draft_to_substack as d

REPO = Path(__file__).resolve().parent


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
    ap.add_argument("draft_id")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    article_dir = REPO / "docs" / "articles" / args.slug
    readme = article_dir / "README.md"
    if not readme.exists():
        print(f"ERR: {readme} not found", file=sys.stderr)
        return 1

    secrets: dict[str, str] = {}
    env_path = REPO / "secrets.env"
    if env_path.exists():
        for line in env_path.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                secrets[k] = v.strip('"').strip("'")
    sid = secrets.get("SUBSTACK_SID", "")
    pub = secrets.get("SUBSTACK_PUB_URL", "mphinance.substack.com")
    if not sid:
        print("ERR: SUBSTACK_SID not in secrets.env", file=sys.stderr)
        return 1

    session = requests.Session()
    session.cookies.set("substack.sid", sid, domain=".substack.com")

    title, tags, body_md = d.parse_article(readme)
    print(f"TITLE:    {title}")
    print(f"SUBTITLE: {tags}")
    print(f"BODY:     {len(body_md)} chars of markdown")

    image_map: dict[str, dict] = {}
    if not args.dry_run:
        uploads = d.upload_all_images(body_md, article_dir, pub, session)
        body_md, image_map = d.rewrite_md_image_refs(body_md, uploads)

    doc = d.md_to_prosemirror(body_md, image_map)
    n_blocks = len(doc["content"])
    n_imgs = sum(1 for b in doc["content"] if b["type"] == "captionedImage")
    print(f"DOC:      {n_blocks} blocks, {n_imgs} captioned images")

    if args.dry_run:
        print(f"\nDRY RUN. Would PUT to draft {args.draft_id}. No changes made.")
        return 0

    user_id = d.get_user_id(session, pub)
    if not user_id:
        raise RuntimeError("Could not resolve user_id — SID may be expired")
    payload = {
        "draft_title": title,
        "draft_subtitle": tags,
        "draft_body": json.dumps(doc),
        "draft_bylines": [{"id": user_id, "is_guest": False}],
        "type": "newsletter",
        "audience": "everyone",
    }
    r = session.put(
        f"https://{pub}/api/v1/drafts/{args.draft_id}",
        json=payload,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        timeout=30,
    )
    if r.status_code not in (200, 201):
        print(f"  draft update failed ({r.status_code}): {r.text[:400]}")
        return 1
    print(f"\nDraft updated: https://{pub}/publish/post/{args.draft_id}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
