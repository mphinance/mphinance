#!/usr/bin/env python3
"""
draft_to_substack.py — Push a docs/articles/<slug>/ folder to Substack as a draft.

Parses README.md (H1 title, *Tags:* line as subtitle, body), uploads any local
images via Substack's /api/v1/image endpoint, then converts the markdown body
into a native ProseMirror doc (Substack's editor schema). Creates the draft
via /api/v1/drafts.

NOTE: Earlier versions of this script used rawHtml wrapping. Substack's API
accepts rawHtml on creation but its editor cannot render it (you see a
"something has gone wrong" error opening the draft). Native ProseMirror nodes
are required.

Usage:
    python3 draft_to_substack.py <slug>
    python3 draft_to_substack.py <slug> --dry-run
"""
from __future__ import annotations

import argparse
import base64
import json
import re
import sys
from pathlib import Path

import mistune
import requests

REPO = Path(__file__).resolve().parent


def parse_article(path: Path) -> tuple[str, str, str]:
    """Return (title, tags_line, body_md)."""
    lines = path.read_text(encoding="utf-8").split("\n")
    title, tags, body_start = "", "", 0
    for i, line in enumerate(lines):
        if not title and line.startswith("# "):
            title = line[2:].strip()
            continue
        if title and not tags and line.strip().startswith("*Tags:"):
            tags = line.strip().strip("*").strip()
            if tags.lower().startswith("tags:"):
                tags = tags[5:].strip()
            body_start = i + 1
            break
    if not title:
        raise ValueError("No H1 title found")
    if not tags:
        raise ValueError("No *Tags:* line found below title")
    return title, tags, "\n".join(lines[body_start:]).strip()


def upload_image(image_path: Path, pub: str, session: requests.Session) -> dict | None:
    """Upload via /api/v1/image. Returns the full JSON response (url, bytes,
    imageWidth, imageHeight, contentType) or None on failure."""
    mime = "image/png" if image_path.suffix.lower() == ".png" else "image/jpeg"
    b64 = base64.b64encode(image_path.read_bytes()).decode()
    data_url = f"data:{mime};base64,{b64}"
    r = session.post(
        f"https://{pub}/api/v1/image",
        json={"image": data_url},
        headers={
            "User-Agent": "Mozilla/5.0",
            "Accept": "application/json",
            "Content-Type": "application/json",
        },
        timeout=60,
    )
    if r.status_code in (200, 201):
        return r.json()
    print(f"  ⚠️ upload failed for {image_path.name} ({r.status_code}): {r.text[:200]}")
    return None


# ── markdown → ProseMirror ──────────────────────────────────────────────────

def inline_nodes(children: list) -> list:
    """Convert mistune inline AST children into ProseMirror text+marks nodes."""
    out: list = []
    for c in children or []:
        t = c.get("type")
        if t == "text":
            out.append({"type": "text", "text": c.get("raw", "")})
        elif t == "linebreak" or t == "softbreak":
            out.append({"type": "text", "text": "\n"})
        elif t == "strong":
            for n in inline_nodes(c.get("children", [])):
                if n.get("type") == "text":
                    n.setdefault("marks", []).append({"type": "strong"})
                out.append(n)
        elif t == "emphasis":
            for n in inline_nodes(c.get("children", [])):
                if n.get("type") == "text":
                    n.setdefault("marks", []).append({"type": "em"})
                out.append(n)
        elif t == "link":
            href = c.get("attrs", {}).get("url") or c.get("link", "")
            for n in inline_nodes(c.get("children", [])):
                if n.get("type") == "text":
                    n.setdefault("marks", []).append(
                        {"type": "link", "attrs": {"href": href}}
                    )
                out.append(n)
        elif t == "codespan":
            out.append({
                "type": "text",
                "text": c.get("raw", ""),
                "marks": [{"type": "code"}],
            })
        else:
            # Fallback: stringify
            raw = c.get("raw", "")
            if raw:
                out.append({"type": "text", "text": raw})
    return out


def paragraph_node(children: list) -> dict:
    return {
        "type": "paragraph",
        "attrs": {"textAlign": None},
        "content": inline_nodes(children),
    }


def block_node(b: dict, image_map: dict[str, dict]) -> dict | None:
    """Convert a mistune block AST node into ProseMirror. Returns None to skip."""
    t = b.get("type")
    if t == "heading":
        level = b.get("attrs", {}).get("level", 2)
        return {
            "type": "heading",
            "attrs": {"textAlign": None, "level": level},
            "content": inline_nodes(b.get("children", [])),
        }
    if t in ("paragraph", "block_text"):
        children = b.get("children", [])
        # If the paragraph is JUST a single image, lift it to a captionedImage block
        if len(children) == 1 and children[0].get("type") == "image":
            img = children[0]
            src = img.get("attrs", {}).get("url") or img.get("src", "")
            alt_children = img.get("children") or []
            alt = "".join(c.get("raw", "") for c in alt_children if c.get("type") == "text")
            return captioned_image_node(src, alt, image_map)
        return paragraph_node(children)
    if t == "thematic_break":
        return {"type": "horizontal_rule"}
    if t == "block_html":
        # A bare <!--paywall--> comment becomes Substack's native paywall divider.
        if "paywall" in b.get("raw", "").lower():
            return {"type": "paywall"}
        return None
    if t == "block_quote":
        return {
            "type": "blockquote",
            "content": [block_node(c, image_map) for c in b.get("children", []) if block_node(c, image_map)],
        }
    if t == "list":
        ordered = b.get("attrs", {}).get("ordered", False)
        node_type = "ordered_list" if ordered else "bullet_list"
        items = []
        for item in b.get("children", []):
            inner = []
            for child in item.get("children", []):
                n = block_node(child, image_map)
                if n:
                    inner.append(n)
            # list_item must contain a paragraph for inline content
            if inner and inner[0].get("type") != "paragraph":
                # mistune wraps loose items differently; normalize
                pass
            items.append({"type": "list_item", "content": inner or [paragraph_node([])]})
        return {"type": node_type, "content": items}
    if t == "block_code":
        return {
            "type": "code_block",
            "attrs": {"language": b.get("attrs", {}).get("info") or None},
            "content": [{"type": "text", "text": b.get("raw", "")}],
        }
    # Unknown block — try to render as paragraph from raw text
    raw = b.get("raw", "").strip()
    if raw:
        return paragraph_node([{"type": "text", "raw": raw}])
    return None


def captioned_image_node(src: str, alt: str, image_map: dict[str, dict]) -> dict:
    """Build a captionedImage > image2 node. Looks up uploaded dimensions in image_map."""
    info = image_map.get(src, {})
    attrs = {
        "src": src,
        "srcNoWatermark": None,
        "fullscreen": None,
        "imageSize": None,
        "height": info.get("imageHeight"),
        "width": info.get("imageWidth"),
        "resizeWidth": None,
        "bytes": info.get("bytes"),
        "alt": alt or None,
        "title": None,
        "type": info.get("contentType") or "image/png",
        "href": None,
        "belowTheFold": False,
        "topImage": False,
        "internalRedirect": None,
    }
    return {
        "type": "captionedImage",
        "content": [{"type": "image2", "attrs": attrs}],
    }


def md_to_prosemirror(body_md: str, image_map: dict[str, dict]) -> dict:
    """Parse markdown to mistune AST then convert to ProseMirror doc."""
    parser = mistune.create_markdown(renderer=None)  # AST mode
    ast = parser(body_md)
    content: list = []
    for b in ast:
        n = block_node(b, image_map)
        if n:
            content.append(n)
    return {"type": "doc", "content": content}


# ── image upload sweep ─────────────────────────────────────────────────────

def upload_all_images(body_md: str, article_dir: Path, pub: str, session: requests.Session) -> dict[str, dict]:
    """Find every local ![alt](file.png) ref, upload, return src→upload_response map keyed by the new hosted URL."""
    pattern = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
    matches = pattern.findall(body_md)
    uploads: dict[str, dict] = {}  # local_src → response
    seen: set[str] = set()
    for alt, src in matches:
        if src.startswith(("http://", "https://")) or src in seen:
            continue
        seen.add(src)
        img_path = (article_dir / src).resolve()
        if not img_path.exists():
            print(f"  ⚠️ image missing: {img_path}")
            continue
        print(f"  uploading {img_path.name}...")
        resp = upload_image(img_path, pub, session)
        if resp:
            uploads[src] = resp
            print(f"    → {resp.get('url')}")
    return uploads


def rewrite_md_image_refs(body_md: str, uploads: dict[str, dict]) -> tuple[str, dict[str, dict]]:
    """Replace local image refs with hosted URLs in the markdown text. Returns
    (new_md, hosted_url → upload_response) for ProseMirror conversion."""
    pattern = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")
    by_hosted: dict[str, dict] = {}

    def replace(m: re.Match) -> str:
        alt, src = m.group(1), m.group(2)
        if src in uploads:
            hosted = uploads[src]["url"]
            by_hosted[hosted] = uploads[src]
            return f"![{alt}]({hosted})"
        return m.group(0)

    new_md = pattern.sub(replace, body_md)
    return new_md, by_hosted


# ── draft creation ─────────────────────────────────────────────────────────

def get_user_id(session: requests.Session, pub: str) -> int | None:
    """Find authenticated user's byline id."""
    r = session.get(
        f"https://{pub}/api/v1/drafts?limit=1",
        headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"},
        timeout=15,
    )
    if r.status_code != 200:
        return None
    data = r.json()
    posts = data if isinstance(data, list) else data.get("posts", [])
    if posts:
        bylines = posts[0].get("publishedBylines", []) or posts[0].get("draft_bylines", [])
        if bylines:
            return bylines[0].get("id")
    return None


def create_draft(title: str, subtitle: str, doc: dict, session: requests.Session, pub: str) -> int | None:
    user_id = get_user_id(session, pub)
    if not user_id:
        raise RuntimeError("Could not resolve user_id — SID may be expired")
    payload = {
        "draft_title": title,
        "draft_subtitle": subtitle,
        "draft_body": json.dumps(doc),
        "draft_bylines": [{"id": user_id, "is_guest": False}],
        "type": "newsletter",
        "audience": "everyone",
    }
    r = session.post(
        f"https://{pub}/api/v1/drafts",
        json=payload,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Content-Type": "application/json",
            "Accept": "application/json",
        },
        timeout=30,
    )
    if r.status_code in (200, 201):
        return r.json().get("id")
    print(f"  draft create failed ({r.status_code}): {r.text[:400]}")
    return None


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("slug")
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

    title, tags, body_md = parse_article(readme)
    print(f"TITLE:    {title}")
    print(f"SUBTITLE: {tags}")
    print(f"BODY:     {len(body_md)} chars of markdown")

    image_map: dict[str, dict] = {}
    if not args.dry_run:
        uploads = upload_all_images(body_md, article_dir, pub, session)
        body_md, image_map = rewrite_md_image_refs(body_md, uploads)

    doc = md_to_prosemirror(body_md, image_map)
    n_blocks = len(doc["content"])
    n_imgs = sum(1 for b in doc["content"] if b["type"] == "captionedImage")
    print(f"DOC:      {n_blocks} blocks, {n_imgs} captioned images")

    if args.dry_run:
        preview = article_dir / "_draft_doc.json"
        preview.write_text(json.dumps(doc, indent=2), encoding="utf-8")
        print(f"\nDRY RUN. ProseMirror doc at {preview}. No draft created.")
        return 0

    draft_id = create_draft(title, tags, doc, session, pub)
    if not draft_id:
        return 1
    print(f"\nDraft created: https://{pub}/publish/post/{draft_id}")
    print("Open in Substack to confirm rendering, then publish.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
