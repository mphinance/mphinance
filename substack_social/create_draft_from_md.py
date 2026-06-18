#!/usr/bin/env python3
"""
create_draft_from_md.py — Push a markdown post to Substack as a draft.

Handles:
  - Uploads any local images referenced via ![alt](file.png) to Substack's /api/v1/image
    and rewrites the body to use the returned S3 URLs.
  - Converts markdown to a Substack-compatible ProseMirror doc (NOT rawHtml — the editor
    crashes on rawHtml; see memory reference-substack-prosemirror-schema).
  - Uses the first image as cover_image.
  - Extracts title from H1 (first line) and optional dek/subtitle from first *italic* line.

Run:
  python substack_social/create_draft_from_md.py docs/substack/drafts/2026-05-24_pulse-built-a-thing.md

Outputs: prints the draft edit URL.
"""

import os
import sys
import json
import base64
import re
from pathlib import Path
import requests
import markdown
from bs4 import BeautifulSoup, NavigableString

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
if not SID:
    sys.exit("ERROR: SUBSTACK_SID not set")

session = requests.Session()
session.cookies.set("substack.sid", SID, domain=".substack.com")
HEADERS = {
    "Content-Type": "application/json",
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
    "Accept": "application/json",
}


# ───────────────────────── image upload ─────────────────────────

def upload_image(path: Path) -> str:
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


def rewrite_image_refs(md_text: str, md_path: Path) -> tuple[str, str | None]:
    """Find every ![alt](local-path) in the markdown, upload the file, rewrite to S3 URL.
    Returns (rewritten_markdown, first_uploaded_url_for_cover).
    """
    cover_url = None
    pattern = re.compile(r"!\[([^\]]*)\]\(([^)]+)\)")

    def repl(m):
        nonlocal cover_url
        alt, src = m.group(1), m.group(2)
        if src.startswith(("http://", "https://")):
            return m.group(0)
        local = (md_path.parent / src).resolve()
        if not local.exists():
            print(f"  ! image not found, skipping: {local}", file=sys.stderr)
            return m.group(0)
        print(f"  uploading {local.name}...")
        url = upload_image(local)
        if cover_url is None:
            cover_url = url
        return f"![{alt}]({url})"

    return pattern.sub(repl, md_text), cover_url


# ─────────────────── ownership / byline ────────────────────────

def get_user_id() -> int:
    r = session.get(f"https://{PUB}/api/v1/drafts?limit=1", headers=HEADERS, timeout=15)
    if r.status_code == 200:
        data = r.json()
        posts = data.get("posts", data) if isinstance(data, dict) else data
        if isinstance(posts, list) and posts:
            bylines = posts[0].get("publishedBylines", [])
            if bylines:
                return bylines[0]["id"]
    r2 = session.get(f"https://{PUB}/api/v1/archive?sort=new&limit=1", headers=HEADERS, timeout=15)
    if r2.status_code == 200 and r2.json():
        bylines = r2.json()[0].get("publishedBylines", [])
        if bylines:
            return bylines[0]["id"]
    raise RuntimeError("Could not resolve user_id from drafts/archive")


# ─────────────────── md → ProseMirror ──────────────────────────
#
# Valid node types per the editor schema: doc, paragraph, heading, text,
# bullet_list, ordered_list, list_item, blockquote, image2, captionedImage,
# caption. Valid marks on text: strong, em, link.

def html_to_pm_nodes(html: str) -> list[dict]:
    """Convert HTML (already-parsed-from-markdown) to a list of PM block nodes."""
    soup = BeautifulSoup(html, "html.parser")
    nodes: list[dict] = []
    for el in soup.children:
        node = block_to_pm(el)
        if node is None:
            continue
        if isinstance(node, list):
            nodes.extend(node)
        else:
            nodes.append(node)
    return nodes


def block_to_pm(el) -> dict | list[dict] | None:
    if isinstance(el, NavigableString):
        s = str(el).strip()
        if not s:
            return None
        return {"type": "paragraph", "content": [{"type": "text", "text": s}]}

    name = el.name.lower() if el.name else ""

    if name in ("h1", "h2", "h3", "h4", "h5", "h6"):
        return {
            "type": "heading",
            "attrs": {"level": int(name[1])},
            "content": inline_to_pm(el),
        }
    if name == "p":
        # Detect "image-only" paragraph and emit captionedImage instead.
        imgs = el.find_all("img", recursive=False)
        if len(imgs) == 1 and not (el.get_text() or "").strip():
            return image_to_captioned(imgs[0])
        kids = inline_to_pm(el)
        if not kids:
            return None
        return {"type": "paragraph", "content": kids}
    if name == "img":
        return image_to_captioned(el)
    if name == "blockquote":
        inner = []
        for child in el.children:
            n = block_to_pm(child)
            if n is None:
                continue
            inner.extend(n if isinstance(n, list) else [n])
        return {"type": "blockquote", "content": inner or [{"type": "paragraph"}]}
    if name in ("ul", "ol"):
        items = []
        for li in el.find_all("li", recursive=False):
            li_content = []
            # Each <li> becomes a list_item containing block-level paragraphs.
            text_buf = inline_to_pm(li)
            if text_buf:
                li_content.append({"type": "paragraph", "content": text_buf})
            for sub in li.find_all(["ul", "ol", "blockquote"], recursive=False):
                sub_node = block_to_pm(sub)
                if sub_node:
                    li_content.append(sub_node)
            items.append({"type": "list_item", "content": li_content or [{"type": "paragraph"}]})
        list_type = "bullet_list" if name == "ul" else "ordered_list"
        attrs = {"start": 1} if name == "ol" else {}
        node: dict = {"type": list_type, "content": items}
        if attrs:
            node["attrs"] = attrs
        return node
    if name == "hr":
        return None  # Substack PM has no hr node; skip
    # Unknown / wrapper element — recurse into children
    if hasattr(el, "children"):
        results = []
        for c in el.children:
            n = block_to_pm(c)
            if n is None:
                continue
            results.extend(n if isinstance(n, list) else [n])
        return results or None
    return None


def image_to_captioned(img_el) -> dict:
    src = img_el.get("src", "")
    alt = img_el.get("alt", "") or ""
    image2 = {"type": "image2", "attrs": {"src": src, "alt": alt}}
    cap_children = []
    if alt and not alt.startswith(("hero", "outliers")):
        cap_children = [{"type": "text", "text": alt}]
    return {
        "type": "captionedImage",
        "content": [image2, {"type": "caption", "content": cap_children}],
    }


def inline_to_pm(el) -> list[dict]:
    """Walk inline children of a block element, emit text nodes with marks."""
    out: list[dict] = []
    for child in el.children:
        out.extend(inline_node(child, marks=[]))
    return out


def inline_node(node, marks: list[dict]) -> list[dict]:
    if isinstance(node, NavigableString):
        text = str(node)
        if not text:
            return []
        result = {"type": "text", "text": text}
        if marks:
            result["marks"] = marks
        return [result]
    name = (node.name or "").lower()
    if name in ("strong", "b"):
        return collect_inline(node, marks + [{"type": "strong"}])
    if name in ("em", "i"):
        return collect_inline(node, marks + [{"type": "em"}])
    if name == "code":
        # No code mark in the schema — fall through to plain text but wrap with backticks visually.
        return collect_inline(node, marks)
    if name == "a":
        href = node.get("href", "")
        link_mark = {"type": "link", "attrs": {"href": href, "target": "_blank", "rel": "noopener", "class": None}}
        return collect_inline(node, marks + [link_mark])
    if name == "br":
        return [{"type": "text", "text": "\n"}]
    if name == "img":
        # inline image — shouldn't happen but be safe
        return []
    # generic inline span / wrapper
    return collect_inline(node, marks)


def collect_inline(parent, marks: list[dict]) -> list[dict]:
    out: list[dict] = []
    for c in parent.children:
        out.extend(inline_node(c, marks))
    return out


# ─────────────────── title/subtitle/body split ────────────────────

def extract_title_and_subtitle(md_text: str) -> tuple[str, str, str]:
    """Returns (title, subtitle, body_md_without_them)."""
    lines = md_text.splitlines()
    title = ""
    subtitle = ""
    body_start = 0

    # First non-empty line should be # Title
    for i, ln in enumerate(lines):
        if not ln.strip():
            continue
        if ln.startswith("# "):
            title = ln[2:].strip()
            body_start = i + 1
        break

    # Next non-empty line: italic subtitle?
    for j in range(body_start, len(lines)):
        if not lines[j].strip():
            continue
        candidate = lines[j].strip()
        if candidate.startswith("*") and candidate.endswith("*") and not candidate.startswith("**"):
            subtitle = candidate.strip("*").strip()
            body_start = j + 1
        break

    return title, subtitle, "\n".join(lines[body_start:]).strip()


def extract_tags(md_text: str) -> tuple[str, list[str]]:
    """Pull a 'Tags: a | b | c' line (pipe-separated) out of the markdown.

    Returns (md_without_tags_line, tags). Matches the first case-insensitive
    'Tags:' line anywhere and strips it from the body so it never renders.
    Substack's tag API is editor-only, so these get carried in the source and
    printed as a reminder to add in the editor's settings panel.
    """
    tags: list[str] = []
    out: list[str] = []
    for ln in md_text.splitlines():
        m = re.match(r"(?i)^\s*tags:\s*(.+?)\s*$", ln)
        if m and not tags:
            tags = [t.strip() for t in m.group(1).split("|") if t.strip()]
            continue  # drop the Tags: line from the body
        out.append(ln)
    return "\n".join(out), tags


# ─────────────────────────── main ───────────────────────────

def publish_draft(draft_id: int, send_email: bool = True) -> dict:
    """Publish a draft. WARNING: triggers subscriber email blast.
    Endpoint: POST /api/v1/drafts/{id}/publish
    """
    r = session.post(
        f"https://{PUB}/api/v1/drafts/{draft_id}/publish",
        json={"send": send_email, "share_automatically": False},
        headers=HEADERS,
        timeout=30,
    )
    if r.status_code not in (200, 201):
        raise RuntimeError(f"publish failed {r.status_code}: {r.text[:300]}")
    return r.json()


def delete_draft(draft_id: int) -> None:
    r = session.delete(
        f"https://{PUB}/api/v1/drafts/{draft_id}",
        headers=HEADERS,
        timeout=15,
    )
    if r.status_code not in (200, 204):
        raise RuntimeError(f"delete failed {r.status_code}: {r.text[:200]}")


def main():
    # Subcommands first
    if len(sys.argv) >= 3 and sys.argv[1] == "--delete":
        delete_draft(int(sys.argv[2]))
        print(f"Deleted draft {sys.argv[2]}")
        return
    if len(sys.argv) >= 3 and sys.argv[1] == "--publish-id":
        result = publish_draft(int(sys.argv[2]))
        url = result.get("canonical_url") or result.get("url") or "(no url returned)"
        print(f"Published: {url}")
        return

    if len(sys.argv) < 2:
        sys.exit("usage: create_draft_from_md.py <path.md> [--publish]")
    md_path = Path(sys.argv[1]).resolve()
    publish_flag = "--publish" in sys.argv[2:]
    if not md_path.exists():
        sys.exit(f"file not found: {md_path}")

    print(f"Reading {md_path.name}...")
    md_text = md_path.read_text(encoding="utf-8")
    md_text, tags = extract_tags(md_text)

    print("Uploading images...")
    md_text, cover_url = rewrite_image_refs(md_text, md_path)

    title, subtitle, body_md = extract_title_and_subtitle(md_text)
    print(f"Title: {title}")
    print(f"Subtitle: {subtitle}")

    html = markdown.markdown(body_md, extensions=["extra", "sane_lists"])
    pm_nodes = html_to_pm_nodes(html)
    body_doc = {"type": "doc", "content": pm_nodes}

    user_id = get_user_id()
    print(f"User: {user_id}")

    payload = {
        "draft_title": title,
        "draft_subtitle": subtitle,
        "draft_body": json.dumps(body_doc),
        "draft_bylines": [{"id": user_id, "is_guest": False}],
        "type": "newsletter",
        "audience": "everyone",
    }
    if cover_url:
        payload["cover_image"] = cover_url

    print("Creating draft...")
    r = session.post(f"https://{PUB}/api/v1/drafts", json=payload, headers=HEADERS, timeout=30)
    if r.status_code not in (200, 201):
        sys.exit(f"draft create failed {r.status_code}: {r.text[:500]}")

    draft = r.json()
    draft_id = draft.get("id")
    edit_url = f"https://{PUB}/publish/post/{draft_id}"
    print()
    print(f"Draft created: {edit_url}")

    if tags:
        print()
        print("Tags (Substack keeps these editor-only, add them in the post settings panel):")
        print("  " + " | ".join(tags))

    if publish_flag:
        print()
        print("Publishing draft (this triggers the subscriber email blast)...")
        result = publish_draft(draft_id)
        live_url = result.get("canonical_url") or result.get("url") or edit_url
        print(f"Published live: {live_url}")


if __name__ == "__main__":
    main()
