#!/usr/bin/env python3
"""Push a workspace post.md to Substack as a DRAFT using native ProseMirror nodes.

Reuses substack_dossier.SubstackClient (the only proven-working path — rawHtml and
body_html are broken). Text renders; the 4 images are uploaded to Substack's S3 and
embedded as safe link nodes (a wrong inline-image node type crashes the whole draft,
so we don't gamble the post on it — drop the PNGs in the editor).

The italic line under the H1 is the subtitle. Current convention is a category
mix with percentages, `*Trading 60% | Mindset 40%*` (see VOICE.md / SUBSTACK.md);
it is passed straight through as the Substack subtitle.

  <!--paywall-->               the paywall break. Also makes the post paid-only, so free
                               readers get everything above it. One per post.
  <!--tags: AI, investing-->   Substack's discovery tags. Must already exist on the pub.

  python3 tools/push_substack.py <workspace>/post.md [--dry-run] [--skip-lint]

Runs tools/voice_lint.py first; lint ERRORs block the push.

Markdown syntax (callouts `!> `, pullquotes `|> `, code fences, `==highlight==`,
<span style="color: gold">, numbered lists) is documented and render-verified in
~/.claude/skills/mph-substack-publish/FORMATTING.md. To recolor a draft Michael
already edited, use tools/substack_draft_color.py instead of re-pushing.
"""
import base64
import os
import uuid
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
from substack_dossier import SubstackClient, _ascii_safe, p, h, bold, italic, link  # noqa: E402

IMAGE_ENDPOINT = "https://substack.com/api/v1/image"  # base64 data-URI -> {url,...}


def upload_image(client, path):
    """Upload a PNG via Substack's working image endpoint. Returns the JSON
    (url + imageWidth/imageHeight + bytes) or None."""
    try:
        low = path.lower()
        mime = ("image/jpeg" if low.endswith((".jpg", ".jpeg"))
                else "image/gif" if low.endswith(".gif") else "image/png")
        b64 = f"data:{mime};base64," + base64.b64encode(open(path, "rb").read()).decode()
        r = client.session.post(IMAGE_ENDPOINT, json={"image": b64},
                                headers=client.headers, timeout=60)
        if r.status_code in (200, 201):
            return r.json()
        print(f"  image upload {r.status_code}: {r.text[:120]}")
    except Exception as e:
        print(f"  image upload error: {e}")
    return None


def image_node(up, alt):
    """Native Substack captionedImage > image2 node (renders inline)."""
    return {"type": "captionedImage", "content": [{
        "type": "image2",
        "attrs": {
            "src": up["url"], "alt": _ascii_safe(alt),
            "fullscreen": False, "imageSize": "normal",
            "height": up.get("imageHeight"), "width": up.get("imageWidth"),
            "type": up.get("contentType", "image/png"), "bytes": up.get("bytes"),
            "srcNoWatermark": None, "resizeWidth": None, "title": None,
            "href": None, "belowTheFold": False, "topImage": False,
            "internalRedirect": None,
        },
    }]}


def code(text):
    """Native Substack inline code mark (monospace `like this`). The article uses
    these heavily for column names (`ema8`, `rsi`); without this they rendered as
    literal backticks and had to be fixed by hand."""
    return {"type": "text", "text": _ascii_safe(text), "marks": [{"type": "code"}]}


COLOR_SPAN = re.compile(r'<span style="color:\s*([^";]+);?">(.+?)</span>')
HIGHLIGHT = re.compile(r'==(.+?)==')

# Named colors for <span style="color: gold">. Tuned for the dark-gold house look
# (same hexes as the dataviz charts) and readable in both reader themes; Substack
# re-tints for dark mode anyway. Raw hex still works for one-offs.
PALETTE = {
    "gold": "#E8B75A", "red": "#FF5D6C", "green": "#2FD18B", "blue": "#6FA8FF",
    "pink": "#FF4FA3", "muted": "#8B90A0",
    "brewers": "#FFC52F", "packers": "#2E8B57",
}


def _with_mark(node, mark):
    node = {"type": "text", "text": node} if isinstance(node, str) else dict(node)
    node["marks"] = list(node.get("marks", [])) + [mark]
    return node


def inline(text):
    """Split a line into PM text nodes honoring `code` spans, **bold**, [text](url)
    links, *italic* runs, and <span style="color: #hex">colored text</span>.
    Code is matched first so its contents are not re-interpreted as bold/italic.

    Colored text is the editor's own text-color tool: TipTap textStyle mark with a
    color attr (any hex/rgb except pure black; Substack renders it as
    <span data-color=...> and re-tints it for dark-mode readers)."""
    if COLOR_SPAN.search(text):
        out, pos = [], 0
        for m in COLOR_SPAN.finditer(text):
            if m.start() > pos:
                out += inline(text[pos:m.start()])
            c = m.group(1).strip()
            mark = {"type": "textStyle", "attrs": {"color": PALETTE.get(c.lower(), c)}}
            out += [_with_mark(n, mark) for n in inline(m.group(2))]
            pos = m.end()
        if pos < len(text):
            out += inline(text[pos:])
        return out
    # ==text== is the editor's highlighter (yellow background marker). Verified to
    # render 2026-10-30 as <mark data-color=...>.
    if HIGHLIGHT.search(text):
        out, pos = [], 0
        for m in HIGHLIGHT.finditer(text):
            if m.start() > pos:
                out += inline(text[pos:m.start()])
            mark = {"type": "highlight", "attrs": {"color": PALETTE["brewers"]}}
            out += [_with_mark(n, mark) for n in inline(m.group(1))]
            pos = m.end()
        if pos < len(text):
            out += inline(text[pos:])
        return out
    out, pos = [], 0
    pat = re.compile(r"`([^`]+)`|\*\*(.+?)\*\*|\[([^\]]+)\]\(([^)]+)\)|\*([^*\n]+?)\*")
    for m in pat.finditer(text):
        if m.start() > pos:
            out.append(_ascii_safe(text[pos:m.start()]))
        if m.group(1) is not None:
            out.append(code(m.group(1)))
        elif m.group(2) is not None:
            # Bold may wrap a link, e.g. **[Get X](url)** — the bold alt matches
            # first and would otherwise render the link as literal text. Detect a
            # link inside and emit a text node carrying BOTH marks.
            lm = re.fullmatch(r"\[([^\]]+)\]\(([^)]+)\)", m.group(2).strip())
            if lm:
                out.append({"type": "text", "text": _ascii_safe(lm.group(1)),
                            "marks": [{"type": "link", "attrs": {"href": lm.group(2)}},
                                      {"type": "bold"}]})
            else:
                out.append(bold(_ascii_safe(m.group(2))))
        elif m.group(3) is not None:
            out.append(link(_ascii_safe(m.group(3)), m.group(4)))
        else:
            out.append(italic(_ascii_safe(m.group(5))))
        pos = m.end()
    if pos < len(text):
        out.append(_ascii_safe(text[pos:]))
    return out or [_ascii_safe(text)]


def code_block(text, language="plaintext"):
    """The editor's own code block: `highlighted_code_block` (language picker, copy
    button, themed box). This is what Substack's toolbar inserts; the older bare
    `code_block` still renders but as a plain <pre>. Language comes from the fence
    (```python); default plaintext. Verified in the editor 2026-10-30."""
    return {"type": "highlighted_code_block",
            "attrs": {"language": language or "plaintext", "nodeId": str(uuid.uuid4())},
            "content": [{"type": "text", "text": _ascii_safe(text)}]}


def callout(paragraphs):
    """Substack's callout box (`calloutBlock`, rendered as div.callout-block: a
    shaded, rounded panel). Written as consecutive `!> ` lines, one paragraph each.
    Node name confirmed from Michael's hand-built glossary draft and a 2026-10-30
    render test."""
    return {"type": "calloutBlock", "content": [p(*para) for para in paragraphs]}


def ordered_list(items):
    """Native numbered list (`1. ` lines). camelCase like bulletList."""
    return {"type": "orderedList", "attrs": {"start": 1}, "content": [
        {"type": "listItem", "content": [p(*it)]} for it in items]}


def blockquote(paragraphs):
    """Native Substack blockquote node (renders as the bordered/indented pull-quote
    box), wrapping one or more paragraph nodes. `paragraphs` is a list of inline-content
    lists, one per line inside the quote."""
    return {"type": "blockquote", "content": [p(*para) for para in paragraphs]}


def hr():
    """Native Substack horizontalRule. `---` used to render as a literal '* * *'
    paragraph; this is the real divider node. The create endpoint's TipTap schema
    is camelCase (see tools/substack_md.py)."""
    return {"type": "horizontalRule"}


def bullet_list(items):
    """Native Substack bulletList > listItem > paragraph. `items` is a list of
    inline-content lists (each the content of one bullet's paragraph). `- ` lines
    used to render as a literal '* ' paragraph; this is a real list. Node names are
    camelCase — the create endpoint 500s on snake_case bullet_list/list_item."""
    return {"type": "bulletList", "content": [
        {"type": "listItem", "content": [p(*it)]} for it in items]}


# "<!--paywall-->", "<!-- PAYWALL HERE -->", "<!-- PAYWALL BREAK - ... -->". A comment that
# only mentions a paywall ("paywalled prompt goes here") is not a break.
PAYWALL = re.compile(r"<!--\W*paywall\b.*-->", re.I)
TAGS = re.compile(r"<!--\s*tags:\s*(.+?)\s*-->", re.I)


def paywall():
    """Substack's paywall break: a top-level node with no attributes. The name comes from
    the editor's own bundle, via @conorbronsdon/substack-mcp."""
    return {"type": "paywall"}


def has_paywall(doc):
    return any(n["type"] == "paywall" for n in doc["content"])


BUTTONS = {"subscribe": ("%%checkout_url%%", "Subscribe now"), "share": ("%%share_url%%", "Share")}


def button(kind):
    url, text = BUTTONS[kind]
    return {"type": "button", "attrs": {"url": url, "text": text, "action": None, "class": None}}


def heading(level, text):
    """Heading whose $TICKER tokens become native cashtag chips."""
    content = []
    for part in re.split(r"(\$[A-Z]{1,5}\b)", _ascii_safe(text)):
        if re.fullmatch(r"\$[A-Z]{1,5}", part):
            content.append({"type": "cashtag", "attrs": {"symbol": part}})
        elif part:
            content.append({"type": "text", "text": part})
    return {"type": "heading", "attrs": {"level": level}, "content": content}


def build_doc(md_path, client, dry):
    lines = open(md_path, encoding="utf-8").read().split("\n")
    title, subtitle, nodes, i = "", "", [], 0
    while i < len(lines):
        ln = lines[i].rstrip()
        s = ln.strip()
        if not title and s.startswith("# "):
            title = _ascii_safe(s[2:].strip()); i += 1; continue
        # The italic line under the H1 is the subtitle (current convention is a
        # category mix like "*Trading 60% | Mindset 40%*"). Pass it straight through.
        if title and not subtitle and s.startswith("*") and s.endswith("*") and len(s) > 2:
            subtitle = _ascii_safe(s.strip("*").strip())
            i += 1; continue
        # Fenced code block: collect verbatim lines (preserve indentation) until the
        # closing fence. Must run BEFORE the blank-line skip so blank code lines survive.
        if s.startswith("```"):
            lang = s[3:].strip() or "plaintext"
            code_lines = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code_lines.append(lines[i]); i += 1
            i += 1  # skip closing fence
            nodes.append(code_block("\n".join(code_lines), lang))
            continue
        if not s:
            i += 1; continue
        # Group consecutive "> " lines into one real blockquote node (one paragraph
        # per line), so a TLDR/pull-quote box round-trips instead of flattening to
        # plain paragraphs on the next push.
        if s.startswith("> "):
            paras = []
            while i < len(lines) and lines[i].strip().startswith("> "):
                paras.append(inline(lines[i].strip()[2:]))
                i += 1
            nodes.append(blockquote(paras))
            continue
        # "|> " lines = Substack's native pullquote (big centered quote), the
        # syntax substack-gateway-oss uses. "> " stays the bordered blockquote.
        if s.startswith("|> "):
            paras = []
            while i < len(lines) and lines[i].strip().startswith("|> "):
                paras.append(inline(lines[i].strip()[3:]))
                i += 1
            nodes.append({"type": "pullquote", "attrs": {"align": None, "color": None},
                          "content": [p(*para) for para in paras]})
            continue
        # "!> " lines = callout box (calloutBlock), one paragraph per line.
        if s.startswith("!> "):
            paras = []
            while i < len(lines) and lines[i].strip().startswith("!> "):
                paras.append(inline(lines[i].strip()[3:]))
                i += 1
            nodes.append(callout(paras))
            continue
        # "1. " / "2. " lines = numbered list.
        if re.match(r"\d+\. ", s):
            items = []
            while i < len(lines) and re.match(r"\d+\. ", lines[i].strip()):
                items.append(inline(re.sub(r"^\d+\. ", "", lines[i].strip())))
                i += 1
            nodes.append(ordered_list(items))
            continue
        # Group consecutive "- " lines into one real bullet_list node.
        if s.startswith("- "):
            items = []
            while i < len(lines) and lines[i].strip().startswith("- "):
                items.append(inline(lines[i].strip()[2:]))
                i += 1
            nodes.append(bullet_list(items))
            continue
        if s.startswith("<!--"):
            if PAYWALL.fullmatch(s):
                if any(n["type"] == "paywall" for n in nodes):
                    sys.exit(f"REFUSING to push: second paywall marker on line {i + 1}. Keep one.")
                nodes.append(paywall())
            elif "paywall" in s.lower():
                nodes.append(p(bold("[PAYWALL: set the break here in the editor]")))
            for kind in BUTTONS:
                if s.lower() == f"<!--{kind}-->":
                    nodes.append(button(kind))
        elif s.startswith("### "):
            nodes.append(heading(3, s[4:].strip()))
        elif s.startswith("## "):
            nodes.append(heading(2, s[3:].strip()))
        elif s.startswith("# "):
            nodes.append(heading(2, s[2:].strip()))
        elif s == "---":
            nodes.append(hr())
        elif s.startswith("!["):
            m = re.match(r"!\[([^\]]*)\]\(([^)]+)\)", s)
            if m:
                alt, fn = m.group(1), m.group(2)
                if dry:
                    nodes.append(p(bold(_ascii_safe(f"[IMAGE: {alt}]"))))
                else:
                    img_path = fn if os.path.isabs(fn) else os.path.join(os.path.dirname(md_path), fn)
                    up = upload_image(client, img_path)
                    if up and up.get("url"):
                        nodes.append(image_node(up, alt))
                    else:
                        nodes.append(p(bold(_ascii_safe(f"[CHART FAILED: {alt} — add by hand]"))))
        elif s.startswith("*") and s.endswith("*") and "**" not in s:
            nodes.append(p(italic(_ascii_safe(s.strip("*").strip()))))
        else:
            nodes.append(p(*inline(s)))
        i += 1
    return title, subtitle, {"type": "doc", "content": nodes}


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if not args:
        print(__doc__); sys.exit(1)
    md_path, dry = args[0], "--dry-run" in sys.argv
    # --section=<slug> files the draft under a publication Section (e.g. data).
    section_slug = next((a.split("=", 1)[1] for a in sys.argv[1:]
                         if a.startswith("--section=")), None)
    # --prefix=<str> prepends to the title (e.g. "[Data Ember] ") — marks automated posts.
    prefix = next((a.split("=", 1)[1] for a in sys.argv[1:]
                   if a.startswith("--prefix=")), "")
    # Voice gate: hard bans (dashes, banned phrases, bad sign-off) block the push.
    # Warnings print so the tells get fixed before Michael reads the draft, not after.
    if "--skip-lint" not in sys.argv:
        from voice_lint import run_file
        n_err, _ = run_file(md_path)
        if n_err:
            print("REFUSING to push: fix the voice_lint ERRORs above (or pass --skip-lint).")
            sys.exit(3)
    client = SubstackClient()
    section_id = None
    if not dry:
        if not client.authenticate():
            print("AUTH FAILED — check SUBSTACK_SID in secrets.env"); sys.exit(2)
        if section_slug:
            section_id = client.section_id_by_slug(section_slug)
            if section_id is None:
                print(f"SECTION '{section_slug}' not found — filing to main pub");
    title, subtitle, doc = build_doc(md_path, client, dry)
    if prefix:
        title = _ascii_safe(prefix) + title
    print(f"TITLE:    {title}")
    print(f"SUBTITLE: {subtitle or '(none — set by hand in editor)'}")
    print(f"SECTION:  {section_slug or '(main)'}" + (f" -> {section_id}" if section_id else ""))
    paid = has_paywall(doc)
    # Substack's editor asks about the audience when you insert a break. The API does not,
    # and a break in an "everyone" post may hide nothing, so set it here.
    audience = "only_paid" if paid else "everyone"
    print(f"PAYWALL:  {'yes, so audience is paid-only' if paid else 'none'}")
    if paid and "paywall" in (doc["content"][0]["type"], doc["content"][-1]["type"]):
        print("  WARNING: the paywall is the first or last thing in the post")
    src = open(md_path, encoding="utf-8").read()
    tags = [t.strip() for m in TAGS.findall(src) for t in m.split(",") if t.strip()]
    print(f"TAGS:     {', '.join(tags) or 'none (add <!--tags: AI, investing-->)'}")
    print(f"NODES:    {len(doc['content'])}  (images: {sum(n.get('type') == 'captionedImage' for n in doc['content'])})")
    if dry:
        print("DRY RUN — no API call."); return
    res = client.create_draft(title, subtitle, doc, section_id=section_id, audience=audience)
    if not (res and res.get("id")):
        print(f"CREATE FAILED: {res}"); return
    draft_id = res["id"]
    # SEO: <!--seo-title: ...--> and <!--seo-desc: ...--> lines in post.md. The
    # subtitle is a category mix, so without these Google shows "Trading 60% | ...".
    seo = {k: m.group(1).strip() for k, pat in (("search_engine_title", r"<!--\s*seo-title:\s*(.+?)-->"),
                                                ("search_engine_description", r"<!--\s*seo-desc:\s*(.+?)-->"))
           if (m := re.search(pat, src))}
    if seo:
        r = client.session.put(f"https://{client.pub}/api/v1/drafts/{draft_id}", json=seo)
        print(f"SEO:      {r.status_code} {seo.get('search_engine_title', '')}")
    else:
        print("SEO:      none set (add <!--seo-title: ...--> / <!--seo-desc: ...--> to post.md)")
    if tags:
        added, problems = client.add_tags(draft_id, tags)
        print(f"TAGGED:   {', '.join(added) or 'nothing'}")
        for problem in problems:
            print(f"  TAG PROBLEM: {problem}")
    print(f"DRAFT: https://mphinance.substack.com/publish/post/{draft_id}")
    # Substack's own checks, borrowed from substack-gateway-oss: the Pangram scan is
    # what drives the reader-facing AI disclosure, so surface it at push time.
    try:
        from substack_gateway import Gateway, fmt_ai, fmt_prepublish
        gw = Gateway(client)
        print(fmt_ai(gw.ai_detection(draft_id)))
        print(fmt_prepublish(gw.prepublish(draft_id)))
    except Exception as e:
        print(f"  (post-push checks skipped: {e})")
    # --publish flips the draft live. GUARDED: only publishes if it is bound to the
    # requested --section (mph's 'only if it's in the Data section' rule), and always
    # send_email=False (web/app only, never an email blast). Absent --publish -> draft.
    if "--publish" in sys.argv:
        if section_id is None:
            print("REFUSING to publish: --publish requires a resolved --section."); return
        if paid:
            print("REFUSING to publish: check the paywall in the editor, then publish there."); return
        pub = client.publish_draft(draft_id, send_email=False,
                                   require_section_id=section_id)
        if pub:
            url = pub.get("canonical_url") or f"https://{client.pub}/p/{pub.get('slug','')}"
            print(f"PUBLISHED (web/app, no email): {url}")
        else:
            print("NOT PUBLISHED — left as draft (section gate or API refusal).")


if __name__ == "__main__":
    main()
