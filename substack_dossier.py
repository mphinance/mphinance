#!/usr/bin/env python3
"""
substack_dossier.py — Auto-draft the daily Alpha Dossier to Substack.

Reads the pipeline's daily output (daily-picks.json, daily-setups.json,
the MD report) and creates a rich Substack draft using rawHtml.

KEY GOTCHAS (Hall of Shame):
  1. Substack's `rawHtml` node type is BROKEN/DEPRECATED (March 2026).
     Even simple `<p>Hello</p>` payload causes the editor to silent fail
     with "Something has gone wrong". DO NOT USE rawHtml.
  2. The `body_html` top-level field creates drafts, but the content is EMPTY.
  3. The ONLY working approach is generating pure native ProseMirror JSON
     (`{'type': 'paragraph'}`, `{'type': 'heading'}`).
  4. Even with native nodes, EMOJI and non-ASCII chars can cause editor bugs.
     Strip them with `_ascii_safe()`.

Usage:
  python3 substack_dossier.py                  # Create draft from today's data
  python3 substack_dossier.py --date 2026-03-05 # Specific date
  python3 substack_dossier.py --dry-run         # Preview without posting

Requires: secrets.env with SUBSTACK_SID, SUBSTACK_PUB_URL
"""
import json, os, sys, re
from pathlib import Path
from datetime import datetime

PROJECT_ROOT = Path(__file__).resolve().parent


def _ascii_safe(text: str) -> str:
    """Convert ALL non-ASCII characters to safe ASCII equivalents.
    
    Substack's rawHtml ProseMirror node breaks on ANY non-ASCII character
    including emoji, em-dashes, middle dots, arrows, etc. The editor shows
    'Something has gone wrong' with no useful error.
    
    Discovered 2026-03-06 after 6+ broken drafts. The ONLY safe approach
    is pure ASCII in rawHtml content.
    """
    # Common substitutions
    replacements = {
        '\u2014': '--',   # em-dash
        '\u2013': '-',    # en-dash
        '\u2192': '->',   # right arrow
        '\u2190': '<-',   # left arrow
        '\u00b7': '|',    # middle dot
        '\u2022': '*',    # bullet
        '\u2018': "'",    # left single quote
        '\u2019': "'",    # right single quote
        '\u201c': '"',    # left double quote
        '\u201d': '"',    # right double quote
        '\u2026': '...',  # ellipsis
        '\u00a0': ' ',    # non-breaking space
    }
    for char, replacement in replacements.items():
        text = text.replace(char, replacement)
    # Strip anything remaining above ASCII
    return text.encode('ascii', 'ignore').decode('ascii')
DOCS = PROJECT_ROOT / "docs"


# ═══════════════════════════════════════════════
# Substack Client
# ═══════════════════════════════════════════════

class SubstackClient:
    def __init__(self):
        import requests
        self.session = requests.Session()
        self.secrets = self._load_secrets()
        self.pub = self.secrets.get("SUBSTACK_PUB_URL", "mphinance.substack.com")
        sid = self.secrets.get("SUBSTACK_SID", "")
        self.session.cookies.set("substack.sid", sid, domain=".substack.com")
        self.headers = {"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"}
        self.user_id = None

    def _load_secrets(self):
        secrets = {}
        env_path = PROJECT_ROOT / "secrets.env"
        if env_path.exists():
            for line in env_path.read_text().splitlines():
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    k, v = line.split('=', 1)
                    secrets[k] = v.strip('"')
        return secrets

    def authenticate(self) -> bool:
        """Get user_id via multiple fallback methods."""
        r = self.session.get(f"https://{self.pub}/api/v1/drafts?limit=1",
                            headers=self.headers, timeout=15)
        if r.status_code == 200:
            drafts = r.json()
            if isinstance(drafts, dict):  # Substack now wraps lists as {"posts": [...]}
                drafts = drafts.get("posts", [])
            if isinstance(drafts, list) and drafts:
                bylines = (drafts[0].get("publishedBylines") or
                          drafts[0].get("draft_bylines") or [])
                if bylines:
                    self.user_id = bylines[0].get("id")
                    return True
        r2 = self.session.get(f"https://{self.pub}/api/v1/archive?sort=new&limit=1",
                             headers=self.headers, timeout=15)
        if r2.status_code == 200:
            posts = r2.json()
            if isinstance(posts, dict):
                posts = posts.get("posts", [])
            if posts:
                bylines = posts[0].get("publishedBylines", [])
                if bylines:
                    self.user_id = bylines[0].get("id")
                    return True
        return False

    def upload_image(self, image_path: str) -> str | None:
        """Upload an image to Substack's S3 and return the URL."""
        try:
            with open(image_path, "rb") as f:
                files = {"file": (os.path.basename(image_path), f, "image/png")}
                r = self.session.post(
                    f"https://{self.pub}/api/v1/media",
                    files=files,
                    headers={"User-Agent": "Mozilla/5.0"},
                    timeout=30
                )
                if r.status_code in (200, 201):
                    data = r.json()
                    return data.get("url") or data.get("imageUrl")
                else:
                    print(f"  ⚠️ Image upload failed ({r.status_code}): {r.text[:100]}")
        except Exception as e:
            print(f"  ⚠️ Image upload error: {e}")
        return None

    def sections(self) -> list:
        """List the publication's sections (read-only)."""
        try:
            r = self.session.get(f"https://{self.pub}/api/v1/publication/sections",
                                 headers=self.headers, timeout=20)
            return r.json() if r.status_code == 200 else []
        except Exception:
            return []

    def section_id_by_slug(self, slug: str):
        """Resolve a section slug (e.g. 'data') to its numeric id, or None."""
        for s in self.sections():
            if s.get("slug") == slug or s.get("name", "").lower() == slug.lower():
                return s.get("id")
        return None

    def create_draft(self, title: str, subtitle: str, doc: dict,
                     section_id=None, audience: str = "everyone") -> dict | None:
        """Create a draft post with ProseMirror doc.

        NOTE: Uses native ProseMirror nodes (paragraph, heading).
        rawHtml and body_html fields are deprecated/broken in Substack API.
        Pass section_id to file the draft under a publication Section.
        """
        payload = {
            "draft_title": title,
            "draft_subtitle": subtitle,
            "draft_body": json.dumps(doc),
            "draft_bylines": [{"id": self.user_id, "is_guest": False}],
            "type": "newsletter",
            "audience": audience,
        }
        r = self.session.post(f"https://{self.pub}/api/v1/drafts",
                             json=payload, headers=self.headers, timeout=30)
        if r.status_code not in (200, 201):
            print(f"  Failed ({r.status_code}): {r.text[:200]}")
            return None
        draft = r.json()
        # Substack's CREATE endpoint ignores draft_section_id; it only binds via a
        # follow-up PUT. section_chosen=True is what the composer reads to show the
        # section as *selected* (draft_section_id alone leaves the picker blank).
        if section_id is not None and draft.get("id"):
            pr = self.session.put(f"https://{self.pub}/api/v1/drafts/{draft['id']}",
                                  json={"draft_section_id": section_id,
                                        "section_chosen": True},
                                  headers=self.headers, timeout=30)
            if pr.status_code in (200, 201):
                draft = pr.json()
            else:
                print(f"  Section PUT failed ({pr.status_code}) — draft filed to main pub")
        return draft

    def add_tags(self, post_id, names: list) -> tuple[list, list]:
        """Put existing discovery tags on a draft or post, matched by name (any case).
        Returns (names now on the post, problems). Never creates a tag: the set is
        curated, and a typo would become a public one.

        Endpoints learned from python-substack and @conorbronsdon/substack-mcp."""
        base = f"https://{self.pub}/api/v1"
        headers = {**self.headers, "Referer": f"https://{self.pub}/publish/post"}

        def call(method, path):
            r = self.session.request(method, base + path, headers=headers, timeout=30)
            if not 200 <= r.status_code < 300:
                raise RuntimeError(f"{method} {path} {r.status_code}: {r.text[:120]}")
            return r

        problems, wanted = [], {}
        try:
            known = {t["name"].strip().lower(): t for t in call("GET", "/publication/post-tag").json()}
            for name in names:
                tag = known.get(name.strip().lower())
                if tag:
                    wanted[tag["id"]] = tag["name"]
                else:
                    problems.append(f"no tag named {name!r}. You have: "
                                    + ", ".join(sorted(t["name"] for t in known.values())))
            if not wanted:
                return [], problems
            for tag_id, name in wanted.items():
                try:
                    call("POST", f"/post/{post_id}/tag/{tag_id}")
                except RuntimeError as e:
                    problems.append(f"{name}: {e}")
            # Read back: report what is on the post, not what we asked for.
            on_post = {t["post_tag_id"] for t in call("GET", f"/post/{post_id}/tag").json()}
        except Exception as e:
            return [], problems + [str(e)]
        problems += [f"{n}: sent but not on the post" for i, n in wanted.items() if i not in on_post]
        return [n for i, n in wanted.items() if i in on_post], problems

    def publish_draft(self, draft_id, *, send_email: bool = False,
                      require_section_id=None) -> dict | None:
        """Publish an existing draft. send_email HARD-DEFAULTS to False (web/app
        only — no subscriber email). If require_section_id is given, the draft's
        draft_section_id MUST match it or we REFUSE to publish (returns None) —
        the gate for mph's 'only if it's in the Data section' rule.

        Substack publish endpoint: POST /api/v1/drafts/{id}/publish with
        {"send": <bool>}. send=False => no email. This is intentionally the ONLY
        place the server is asked to publish; everything else stays a draft.
        """
        # Verify current draft state before publishing (section gate + not already live).
        d = self.session.get(f"https://{self.pub}/api/v1/drafts/{draft_id}",
                             headers=self.headers, timeout=20)
        if d.status_code != 200:
            print(f"  publish: cannot read draft {draft_id} ({d.status_code}) — REFUSING")
            return None
        draft = d.json()
        if require_section_id is not None:
            bound = draft.get("draft_section_id")
            if bound != require_section_id:
                print(f"  publish: draft_section_id={bound} != required {require_section_id} "
                      f"— REFUSING to publish (not in the required section)")
                return None
        # The pub has a Data section, so Substack 400s "Please choose a section"
        # unless section_chosen is set, even for the main feed.
        if not draft.get("section_chosen"):
            self.session.put(f"https://{self.pub}/api/v1/drafts/{draft_id}",
                             json={"section_chosen": True}, headers=self.headers, timeout=20)
        r = self.session.post(f"https://{self.pub}/api/v1/drafts/{draft_id}/publish",
                             json={"send": bool(send_email)},
                             headers=self.headers, timeout=60)
        if r.status_code not in (200, 201):
            print(f"  publish failed ({r.status_code}): {r.text[:200]}")
            return None
        return r.json()


# ═══════════════════════════════════════════════
# Screenshot Capture
# ═══════════════════════════════════════════════

def _capture_report_screenshot(report_html_path: str) -> str | None:
    """Capture a screenshot of the HTML report using Playwright. Returns path or None."""
    try:
        from playwright.sync_api import sync_playwright
        screenshot_path = report_html_path.replace(".html", "_preview.png")
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            context = browser.new_context(viewport={"width": 1200, "height": 800})
            page = context.new_page()
            page.goto(f"file://{report_html_path}", wait_until="networkidle", timeout=15000)
            page.screenshot(path=screenshot_path, full_page=False)
            browser.close()
        return screenshot_path
    except Exception as e:
        print(f"  [WARN] Screenshot capture failed: {e}")
        return None


# ═══════════════════════════════════════════════
# Dossier → ProseMirror Doc
# ═══════════════════════════════════════════════

def p(*texts):
    content = []
    for t in texts:
        if isinstance(t, dict):
            content.append(t)
        else:
            content.append({'type': 'text', 'text': str(t)})
    return {'type': 'paragraph', 'content': content}

def h(level, text):
    return {'type': 'heading', 'attrs': {'level': level}, 'content': [{'type': 'text', 'text': str(text)}]}

def _add_mark(node_or_text, mark):
    if isinstance(node_or_text, dict):
        node = dict(node_or_text)
        node['marks'] = node.get('marks', []) + [mark]
        return node
    return {'type': 'text', 'text': str(node_or_text), 'marks': [mark]}

def bold(text):
    return _add_mark(text, {'type': 'bold'})

def italic(text):
    return _add_mark(text, {'type': 'italic'})

def link(text, url):
    return _add_mark(text, {'type': 'link', 'attrs': {'href': url}})

def img(url, alt):
    # Depending on schema, images might be different, but text link is safer
    return p(link(f"[IMAGE: {alt}]", url))

def build_dossier_doc(date: str, client=None) -> tuple[str, str, dict]:
    """Read today's pipeline data and build a Substack-ready doc.

    Uses native ProseMirror nodes (paragraph, heading) as rawHtml
    and body_html are broken/deprecated in Substack's API.
    """
    picks_path = DOCS / "api" / "daily-picks.json"
    setups_path = DOCS / "api" / "daily-setups.json"
    report_path = DOCS / "reports" / f"{date}_alpha_dossier.md"
    report_html_path = DOCS / "reports" / f"{date}_alpha_dossier.html"

    picks_data = json.loads(picks_path.read_text()) if picks_path.exists() else {}
    setups_data = json.loads(setups_path.read_text()) if setups_path.exists() else {}
    report_md = report_path.read_text() if report_path.exists() else ""

    # Extract AI narrative
    ai_narrative = ""
    narrative_match = re.search(r'## \S*AI Synthesis\n\n(.*?)(?=\n## )', report_md, re.DOTALL)
    if narrative_match:
        ai_narrative = narrative_match.group(1).strip()

    # Extract VIX info
    vix_match = re.search(r'## VIX Regime: ([\d.]+) .* (\w+)', report_md)
    vix_val = vix_match.group(1) if vix_match else "?"
    vix_regime = vix_match.group(2) if vix_match else "?"

    picks = picks_data.get("picks", [])[:5]
    day_trades = setups_data.get("day_trade", {}).get("picks", [])[:3]
    swings = setups_data.get("swing", {}).get("picks", [])[:3]
    csps = setups_data.get("csp", {}).get("picks", [])[:3]

    report_url = f"https://mphinance.github.io/mphinance/reports/{date}_alpha_dossier.html"

    nodes = []

    # Screenshot (if Playwright available and client provided)
    if report_html_path.exists() and client:
        print("  📸 Capturing report screenshot...")
        screenshot_path = _capture_report_screenshot(str(report_html_path))
        if screenshot_path:
            img_url = client.upload_image(screenshot_path)
            if img_url:
                nodes.append(img(img_url, f"Alpha Dossier {date}"))

    # Prominent report link
    nodes.append(p(bold(link(f"View Full Interactive Report -- {date}", report_url))))
    nodes.append(p(italic(f"Ember | {date} | VIX {vix_val} ({vix_regime})")))

    # AI Synthesis
    nodes.append(h(2, "AI Synthesis"))
    if ai_narrative:
        for para in ai_narrative.split("\n\n"):
            cleaned = _ascii_safe(para.strip())
            if cleaned:
                # Basic bold text support only (split by **)
                parts = re.split(r'\*\*(.*?)\*\*', cleaned)
                children = []
                for i, part in enumerate(parts):
                    if i % 2 == 0:
                        if part: children.append(part)
                    else:
                        children.append(bold(part))
                if children:
                    nodes.append(p(*children))
    else:
        nodes.append(p(italic("AI narrative not available for this report.")))

    # Market Pulse
    pulse_match = re.search(r'## Market Pulse\n\n(.*?)(?=\n## )', report_md, re.DOTALL)
    if pulse_match:
        nodes.append(h(2, f"Market Pulse -- VIX {vix_val} ({vix_regime})"))
        for line in pulse_match.group(1).strip().split("\n"):
            if line.startswith("- "):
                text = line[2:]
                circle = ""
                # Extract emoji circle if present (🟢, 🔴, ⚪)
                if text.startswith("🟢 ") or text.startswith("🔴 ") or text.startswith("⚪ "):
                    circle = text[:2]
                    text = text[2:]
                
                cleaned = _ascii_safe(text)
                parts = re.split(r'\*\*(.*?)\*\*', cleaned)
                
                children = ["• "]
                if circle:
                    children.append(circle)
                
                for i, part in enumerate(parts):
                    if i % 2 == 0:
                        if part: children.append(part)
                    else:
                        children.append(bold(part))
                
                if children:
                    nodes.append(p(*children))

    # Top Momentum Picks
    nodes.append(h(2, "Today's Top Setups"))
    if picks:
        medal_map = {1: "#1 GOLD", 2: "#2 SILVER", 3: "#3 BRONZE"}
        for pk in picks:
            rank = pk.get("rank", 0)
            medal = medal_map.get(rank, f"#{rank}")
            ticker = pk["ticker"]
            score = pk.get("score", 0)
            grade = pk.get("grade", "?")
            price = pk.get("price", 0)
            ema = pk.get("ema_stack", "")
            company = pk.get("company", "")
            line = f"{medal} {ticker}"
            if company: line += f" -- {company}"
            line += f" | ${price:.2f} | Score: {score} | Grade: {grade}"
            if ema: line += f" | {ema}"
            nodes.append(p(bold(_ascii_safe(line))))
    else:
        nodes.append(p(italic("No scored picks today.")))

    # 3×3 Setups
    nodes.append(h(2, "3-Style Setups"))
    for label, emoji, style_picks in [
        ("Day Trade -- Breakout", ">>", day_trades),
        ("Swing Trade -- Pullback", "<<", swings),
        ("Cash-Secured Put -- Wheel", "$$", csps),
    ]:
        nodes.append(h(3, _ascii_safe(f"{emoji} {label}")))
        if style_picks:
            for sp in style_picks:
                ticker = sp.get("ticker", "?")
                why = _ascii_safe(sp.get("why", ""))
                if sp.get("vopr_grade"):
                    detail = f"VoPR: {sp['vopr_grade']}"
                    if sp.get("vrp_ratio"):
                        detail += f" | VRP {sp['vrp_ratio']:.2f}"
                else:
                    score = sp.get("score", "")
                    grade = sp.get("grade", "")
                    detail = f"Score: {score} | Grade: {grade}" if score else ""
                
                parts = [bold(_ascii_safe(ticker))]
                if detail: parts.append(f" -- {detail}")
                if why: parts.append(italic(f" ({why})"))
                nodes.append(p(*parts))
        else:
            nodes.append(p(italic("No setups today")))

    # Institutional Signals
    inst_buy_match = re.findall(r'\[(\w+)\].*?(?:—|--) (.*?)(?:\(|Conv)', report_md)
    if inst_buy_match:
        nodes.append(h(2, "Institutional Flow (TickerTrace)"))
        for ticker, name in inst_buy_match[:5]:
            nodes.append(p("• ", link(ticker, f"https://www.tradingview.com/symbols/{ticker}/chart/"), f" -- {_ascii_safe(name.strip())}"))

    # Footer
    nodes.append(p(italic("This report is for informational and educational purposes only. Not financial advice. "),
                   link("Full dossier ->", report_url)))
    nodes.append(p("-- ", link("mphinance.com", "https://mphinance.com"),
                   " | ", link("GitHub", "https://github.com/mphinance/mphinance"),
                   " | ", link("API Docs", "http://mphinance.com:8002/docs")))

    title = f"ALPHA.DOSSIER // {date}"
    subtitle = f"Ember | VIX {vix_val} ({vix_regime}) | {len(picks)} scored tickers"
    
    doc = {"type": "doc", "content": nodes}

    return title, subtitle, doc


# ═══════════════════════════════════════════════
# Main
# ═══════════════════════════════════════════════

def main():
    import argparse
    parser = argparse.ArgumentParser(description="Draft daily dossier to Substack")
    parser.add_argument("--date", default=datetime.now().strftime("%Y-%m-%d"))
    parser.add_argument("--dry-run", action="store_true", help="Preview without posting")
    args = parser.parse_args()

    print(f"📰 Building dossier draft for {args.date}...")

    # Auth first so we can pass client for screenshot upload
    client = None
    if not args.dry_run:
        client = SubstackClient()
        print("🔑 Authenticating...")
        if not client.authenticate():
            print("❌ Auth failed — refresh your SID")
            print("   python3 substack_sid_refresh.py")
            return
        print(f"✅ Authenticated as user {client.user_id}")

    title, subtitle, doc = build_dossier_doc(args.date, client=client)
    print(f"   Title: {title}")
    print(f"   Subtitle: {subtitle}")
    print(f"   Nodes: {len(doc['content'])}")

    if args.dry_run:
        print("\n[DRY RUN] Would create draft:")
        print(json.dumps(doc, indent=2)[:2000])
        return

    # Create draft
    print("Creating draft...")
    result = client.create_draft(title, subtitle, doc)
    if result:
        draft_id = result.get("id")
        print(f"Draft created!")
        print(f"   Edit: https://{client.pub}/publish/post/{draft_id}")
        print(f"   Preview, review, and PUBLISH from your dashboard")
    else:
        print("Failed to create draft")


if __name__ == "__main__":
    main()
