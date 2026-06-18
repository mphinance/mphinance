#!/usr/bin/env python3
"""Update the existing 'Free Preview' draft (190896066) to be a 'Free Chapter'
announcement post for the now-released full Options Field Manual.

Changes:
  - Title:    'The Options Field Manual — Free Preview' → '... — Free Chapter'
  - Audience: only_paid → everyone (full book is free, no reason to gate the chapter)
  - Body:     replace opening 'preview' paragraph with book-is-out intro
  - Body:     append download links + TraderDaddy.Pro footer
"""
import os
import sys
import json
import requests
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
for line in (ROOT / "secrets.env").read_text(encoding="utf-8").splitlines():
    if line.startswith("SUBSTACK_SID="):
        os.environ["SUBSTACK_SID"] = line.split("=", 1)[1].strip()
        break

SID = os.environ["SUBSTACK_SID"]
PUB = "mphinance.substack.com"
USER_ID = 108093971
DRAFT_ID = 190896066

s = requests.Session()
s.cookies.set("substack.sid", SID, domain=".substack.com")
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json", "Content-Type": "application/json"}

# Fetch current state
r = s.get(f"https://{PUB}/api/v1/drafts/{DRAFT_ID}", headers=H, timeout=15)
r.raise_for_status()
current = r.json()
body_raw = current.get("draft_body", "")
body = json.loads(body_raw) if isinstance(body_raw, str) else body_raw
content = body.get("content", [])
print(f"Loaded draft: {len(content)} top-level nodes")
print(f"Current title: {current.get('draft_title') or current.get('title')}")

# ── Replace the first paragraph (the 'free preview' intro) ─────────
EPUB_URL = "https://github.com/mphinance/mphinance/releases/download/ofm-v2.0/The_Options_Field_Manual_v2.epub"
PDF_URL  = "https://github.com/mphinance/mphinance/releases/download/ofm-v2.0/The_Options_Field_Manual_v2.pdf"
TD_URL   = "https://www.traderdaddy.pro/?ref=8DUEMWAJ"

NEW_INTRO = [
    {"type": "paragraph", "attrs": {"textAlign": None}, "content": [
        {"type": "text", "marks": [{"type": "em"}],
         "text": "The full Options Field Manual is out. Free. "},
        {"type": "text", "marks": [{"type": "em"}, {"type": "link", "attrs": {"href": EPUB_URL, "target": "_blank", "rel": "noopener", "class": None}}],
         "text": "EPUB here"},
        {"type": "text", "marks": [{"type": "em"}], "text": ", "},
        {"type": "text", "marks": [{"type": "em"}, {"type": "link", "attrs": {"href": PDF_URL, "target": "_blank", "rel": "noopener", "class": None}}],
         "text": "PDF here"},
        {"type": "text", "marks": [{"type": "em"}],
         "text": ". 11 chapters, ~17,000 words, both sides of the contract. What you’re reading below is Chapter 4 — the Wheel Strategy Deep Dive. If this chapter clicks, the rest of the manual is for you. And if you want to actually trade these strategies live with the rest of us, that’s "},
        {"type": "text", "marks": [{"type": "em"}, {"type": "link", "attrs": {"href": TD_URL, "target": "_blank", "rel": "noopener", "class": None}}],
         "text": "TraderDaddy.Pro"},
        {"type": "text", "marks": [{"type": "em"}],
         "text": ". Do your own damn due diligence — I’m not a financial advisor, and this ain’t advice :)"},
    ]},
]

# Find and replace the first paragraph if it's the old 'free preview' intro
def is_old_intro(node):
    if node.get("type") != "paragraph":
        return False
    text_parts = []
    for c in node.get("content", []) or []:
        if c.get("type") == "text":
            text_parts.append(c.get("text", ""))
    joined = "".join(text_parts)
    return "free preview of The Options Field Manual" in joined

# Strip the first old-intro paragraph and the "— MPH" sign-off that follows it
new_content = list(NEW_INTRO)
skipped_intro = False
skipped_mph = False
for i, node in enumerate(content):
    if not skipped_intro and is_old_intro(node):
        skipped_intro = True
        continue
    if skipped_intro and not skipped_mph and node.get("type") == "paragraph":
        # Check if it's the "— MPH" line
        text_parts = []
        for c in node.get("content", []) or []:
            if c.get("type") == "text":
                text_parts.append(c.get("text", ""))
        joined = "".join(text_parts).strip()
        if joined in ("— MPH", "—MPH"):
            skipped_mph = True
            continue
    new_content.append(node)

print(f"Replaced intro. New content has {len(new_content)} nodes (was {len(content)}).")

# ── Append the footer ──────────────────────────────────────────────
FOOTER = [
    {"type": "horizontal_rule"},
    {"type": "heading", "attrs": {"textAlign": None, "level": 2}, "content": [
        {"type": "text", "text": "Read the rest free"}
    ]},
    {"type": "paragraph", "attrs": {"textAlign": None}, "content": [
        {"type": "text", "text": "That was Chapter 4. The full manual covers the other ten:"}
    ]},
    {"type": "bullet_list", "content": [
        {"type": "list_item", "content": [
            {"type": "paragraph", "attrs": {"textAlign": None}, "content": [
                {"type": "text", "marks": [{"type": "strong"}], "text": "Part I — The Mechanics: "},
                {"type": "text", "text": "Options 101, the Greeks, Implied Volatility"},
            ]}
        ]},
        {"type": "list_item", "content": [
            {"type": "paragraph", "attrs": {"textAlign": None}, "content": [
                {"type": "text", "marks": [{"type": "strong"}], "text": "Part II — The Seller’s Edge: "},
                {"type": "text", "text": "Wheel (this chapter), Credit Spreads, Iron Condors"},
            ]}
        ]},
        {"type": "list_item", "content": [
            {"type": "paragraph", "attrs": {"textAlign": None}, "content": [
                {"type": "text", "marks": [{"type": "strong"}], "text": "Part III — The Buyer’s Edge: "},
                {"type": "text", "text": "Long Calls & Puts, Debit Spreads, 0DTE"},
            ]}
        ]},
        {"type": "list_item", "content": [
            {"type": "paragraph", "attrs": {"textAlign": None}, "content": [
                {"type": "text", "marks": [{"type": "strong"}], "text": "Part IV — Systematizing the Trade: "},
                {"type": "text", "text": "Position Sizing, the Greeks Dashboard"},
            ]}
        ]},
    ]},
    {"type": "paragraph", "attrs": {"textAlign": None}, "content": [
        {"type": "text", "marks": [{"type": "strong"}], "text": "Download free:"},
    ]},
    {"type": "bullet_list", "content": [
        {"type": "list_item", "content": [
            {"type": "paragraph", "attrs": {"textAlign": None}, "content": [
                {"type": "text", "marks": [{"type": "link", "attrs": {"href": EPUB_URL, "target": "_blank", "rel": "noopener", "class": None}}],
                 "text": "EPUB"},
                {"type": "text", "text": " for Kindle, Apple Books, Kobo, Calibre, any e-reader"},
            ]}
        ]},
        {"type": "list_item", "content": [
            {"type": "paragraph", "attrs": {"textAlign": None}, "content": [
                {"type": "text", "marks": [{"type": "link", "attrs": {"href": PDF_URL, "target": "_blank", "rel": "noopener", "class": None}}],
                 "text": "PDF"},
                {"type": "text", "text": " if you want fixed layout or want to print it"},
            ]}
        ]},
    ]},
    {"type": "paragraph", "attrs": {"textAlign": None}, "content": [
        {"type": "text", "text": "If reading the book gets you curious about actually trading it: "},
        {"type": "text", "marks": [{"type": "strong"}, {"type": "link", "attrs": {"href": TD_URL, "target": "_blank", "rel": "noopener", "class": None}}],
         "text": "TraderDaddy.Pro"},
        {"type": "text", "text": " is where I do this every session, with the rest of the crew, in real time. The book is the manual. TraderDaddy is the live fire range."},
    ]},
    {"type": "paragraph", "attrs": {"textAlign": None}, "content": [
        {"type": "text", "text": "— Michael"},
    ]},
]

new_content.extend(FOOTER)
print(f"Appended footer. Final content has {len(new_content)} nodes.")

new_body = {"type": "doc", "content": new_content}

# ── PUT update ─────────────────────────────────────────────────────
payload = {
    "draft_title": "The Options Field Manual — Free Chapter",
    "draft_subtitle": current.get("draft_subtitle") or current.get("subtitle") or "A Momentum Phinance Guide to Buying, Selling, and Surviving Derivatives",
    "draft_body": json.dumps(new_body),
    "draft_bylines": [{"id": USER_ID, "is_guest": False}],
    "audience": "everyone",
    "type": "newsletter",
}
# Preserve cover image if present
if current.get("cover_image"):
    payload["cover_image"] = current["cover_image"]

r2 = s.put(f"https://{PUB}/api/v1/drafts/{DRAFT_ID}", json=payload, headers=H, timeout=30)
print(f"\nPUT status: {r2.status_code}")
if r2.status_code in (200, 201):
    print("OK. Edit URL:")
    print(f"  https://{PUB}/publish/post/{DRAFT_ID}")
    print(f"Public slug: https://{PUB}/p/{current.get('slug')}")
else:
    print(f"  body: {r2.text[:400]}")
    sys.exit(1)
