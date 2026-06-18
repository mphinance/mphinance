#!/usr/bin/env python3
"""
post_note.py - Publish a Substack Note (not a draft post) with optional inline images.

Why this exists:
  The vendored substack-api lib at vendor/substack-api supports text-only Notes and
  Notes with link-card attachments, but does NOT support inline images in the body.
  Substack's web Notes UI does embed images, so the underlying API accepts them.
  This script bypasses the lib's typed builder and posts the raw ProseMirror doc
  directly, with image upload + image2 nodes matching the pattern from
  create_draft_from_md.py.

Auth:
  Reads SUBSTACK_SID from secrets.env (same cookie create_draft_from_md.py uses).

Endpoints used:
  POST /api/v1/image            - upload PNG/JPEG, returns S3 URL
  POST /api/v1/comment/feed     - publish the Note, returns Note record incl. id
  DELETE /api/v1/comment/{id}   - delete a Note (--delete <id>)

Body markdown shape (very small subset):
  - Paragraphs separated by blank lines
  - **bold** and *italic* inline marks
  - [text](url) links
  - ![alt](relative/path.png) on its own line uploads + inlines the image

Usage:
  python substack_social/post_note.py <body.md>                 # dry-run preview
  python substack_social/post_note.py <body.md> --post          # publish live
  python substack_social/post_note.py --delete <comment_id>     # remove a Note

CAUTION: Notes go live immediately and appear in subscriber feeds. There is no
draft state for Notes. Always run without --post first to inspect the body.
"""

from __future__ import annotations

import argparse
import base64
import json
import os
import re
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

SID = os.environ.get("SUBSTACK_SID", "")
PUB = os.environ.get("SUBSTACK_HOSTNAME", "mphinance.substack.com")

session = requests.Session()
HEADERS = {
    "Content-Type": "application/json",
    "Accept": "application/json",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
}


def require_auth() -> None:
    if not SID:
        sys.exit("ERROR: SUBSTACK_SID not set (looked in secrets.env and env vars)")
    session.cookies.set("substack.sid", SID, domain=".substack.com")


# ───────────────────── image upload ─────────────────────

def upload_image(path: Path) -> str:
    if not path.exists():
        raise FileNotFoundError(path)
    b64 = base64.b64encode(path.read_bytes()).decode("ascii")
    ext = path.suffix.lower().lstrip(".") or "png"
    if ext == "jpg":
        ext = "jpeg"
    r = session.post(
        f"https://{PUB}/api/v1/image",
        json={"image": f"data:image/{ext};base64,{b64}"},
        headers=HEADERS,
        timeout=60,
    )
    if r.status_code not in (200, 201):
        raise RuntimeError(f"image upload failed {r.status_code}: {r.text[:200]}")
    return r.json()["url"]


# ───────────────────── markdown → ProseMirror ─────────────────────
#
# Notes ProseMirror schema (inferred from vendored types + the official editor):
#   doc > [paragraph | bulletList | orderedList | image2 | captionedImage]
#   paragraph > [text (with bold/italic/link/code marks)]
# This script supports a narrow but useful subset.

INLINE_PATTERN = re.compile(
    r"(\*\*[^*]+\*\*)"          # **bold**
    r"|(\*[^*]+\*)"             # *italic*
    r"|(\[[^\]]+\]\([^)]+\))"   # [text](url)
)


def inline_to_nodes(text: str) -> list[dict]:
    out: list[dict] = []
    i = 0
    for m in INLINE_PATTERN.finditer(text):
        if m.start() > i:
            out.append({"type": "text", "text": text[i:m.start()]})
        token = m.group(0)
        if token.startswith("**"):
            out.append({"type": "text", "text": token[2:-2], "marks": [{"type": "bold"}]})
        elif token.startswith("*"):
            out.append({"type": "text", "text": token[1:-1], "marks": [{"type": "italic"}]})
        elif token.startswith("["):
            mm = re.match(r"\[([^\]]+)\]\(([^)]+)\)", token)
            if mm:
                out.append({
                    "type": "text",
                    "text": mm.group(1),
                    "marks": [{"type": "link", "attrs": {"href": mm.group(2)}}],
                })
        i = m.end()
    if i < len(text):
        out.append({"type": "text", "text": text[i:]})
    return out


def create_image_attachment(image_url: str) -> str:
    """POST /comment/attachment with type:'image' to register an image as an attachment."""
    r = session.post(
        f"https://{PUB}/api/v1/comment/attachment/",
        json={"url": image_url, "type": "image"},
        headers=HEADERS,
        timeout=30,
    )
    if r.status_code not in (200, 201):
        raise RuntimeError(f"image attachment failed {r.status_code}: {r.text[:300]}")
    return r.json()["id"]


def md_to_body(md_text: str, md_path: Path, do_upload: bool) -> tuple[dict, list[str]]:
    """Convert tiny markdown body to a Notes ProseMirror doc.

    Image references are NOT inlined as image2 nodes (Substack rejects those with
    HTTP 500 for Notes). Instead they are uploaded, registered as image-type
    attachments, and the resulting attachmentIds are returned for the publish call.

    Returns (bodyJson, attachment_ids).
    """
    content: list[dict] = []
    attachment_ids: list[str] = []

    blocks = re.split(r"\n\s*\n", md_text.strip())

    for block in blocks:
        block = block.strip()
        if not block:
            continue
        img_match = re.fullmatch(r"!\[([^\]]*)\]\(([^)]+)\)", block)
        if img_match:
            _alt, src = img_match.group(1), img_match.group(2)
            if src.startswith(("http://", "https://")):
                image_url = src
            elif do_upload:
                local = (md_path.parent / src).resolve()
                print(f"  uploading {local.name}...", file=sys.stderr)
                image_url = upload_image(local)
            else:
                print(f"  (dry-run) would upload+attach: {src}", file=sys.stderr)
                continue
            if do_upload:
                print(f"  registering image attachment...", file=sys.stderr)
                aid = create_image_attachment(image_url)
                attachment_ids.append(aid)
            continue

        # Plain paragraph — collapse internal single newlines to spaces.
        para_text = " ".join(line.strip() for line in block.splitlines())
        nodes = inline_to_nodes(para_text)
        if not nodes:
            continue
        content.append({"type": "paragraph", "content": nodes})

    body_json = {
        "type": "doc",
        "attrs": {"schemaVersion": "v1"},
        "content": content,
    }
    return body_json, attachment_ids


# ───────────────────── publish / delete ─────────────────────

def publish_note(body_json: dict, attachment_ids: list[str] | None = None) -> dict:
    payload = {
        "bodyJson": body_json,
        "tabId": "for-you",
        "surface": "feed",
        "replyMinimumRole": "everyone",
    }
    if attachment_ids:
        payload["attachmentIds"] = attachment_ids
    r = session.post(
        f"https://{PUB}/api/v1/comment/feed/",
        json=payload,
        headers=HEADERS,
        timeout=30,
    )
    if r.status_code not in (200, 201):
        raise RuntimeError(f"publish failed {r.status_code}: {r.text[:400]}")
    return r.json()


def delete_note(note_id: str) -> None:
    r = session.delete(
        f"https://{PUB}/api/v1/comment/{note_id}",
        headers=HEADERS,
        timeout=30,
    )
    if r.status_code not in (200, 204):
        raise RuntimeError(f"delete failed {r.status_code}: {r.text[:400]}")


# ───────────────────── CLI ─────────────────────

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("body", nargs="?", help="path to markdown body file")
    ap.add_argument("--post", action="store_true", help="actually publish (default is dry-run)")
    ap.add_argument("--delete", metavar="ID", help="delete a Note by its comment id")
    args = ap.parse_args()

    require_auth()

    if args.delete:
        delete_note(args.delete)
        print(f"deleted {args.delete}")
        return

    if not args.body:
        sys.exit("ERROR: pass a markdown body file (or --delete <id>)")

    md_path = Path(args.body).resolve()
    md_text = md_path.read_text(encoding="utf-8")
    body_json, attachment_ids = md_to_body(md_text, md_path, do_upload=args.post)

    print("──── bodyJson preview ────", file=sys.stderr)
    print(json.dumps(body_json, indent=2))
    print("──── end preview ────", file=sys.stderr)

    if not args.post:
        print("\n(dry-run — pass --post to publish)", file=sys.stderr)
        return

    resp = publish_note(body_json, attachment_ids)
    note_id = resp.get("id") or resp.get("comment", {}).get("id")
    print(f"\nPUBLISHED. note id: {note_id}", file=sys.stderr)
    print(f"response keys: {list(resp.keys())}", file=sys.stderr)
    print(json.dumps(resp, indent=2)[:1500])


if __name__ == "__main__":
    main()
