#!/usr/bin/env python3
"""Build the HOOD vs BULL report: full markdown, HTML, and infographic HTML sources.

Renders the infographics to PNG with render.mjs, which uses mph-figure's Playwright.
"""
import base64
import json
import re
import subprocess
from datetime import date
from pathlib import Path

import markdown

ROOT = Path(__file__).parent
SURFACE, CARD, LINE = "#12161c", "#1a2029", "#2b333f"
INK, INK2, MUTED = "#eef0f3", "#b7bec9", "#8b94a3"
HOOD, BULL, SPY = "#199e70", "#d95926", "#8b94a3"
FONT = "Inter, 'Helvetica Neue', Arial, sans-serif"

ROUNDS = [(1, "Opening statements"), (2, "Cross-examination"), (3, "Stress test and numbers"), (4, "Closing")]
SEATS = [("bull-tape", "Bull: Tape"), ("bull-product", "Bull: Product"), ("bull-valuation", "Bull: Valuation"),
         ("bear-tape", "Bear: Tape"), ("bear-product", "Bear: Product"), ("bear-valuation", "Bear: Valuation")]
TRANSCRIPT_NOTE = ("Transcript as written by each seat, before the fact-check. It contains errors the seats made "
                   "and later withdrew, so read \"What got killed or corrected\" first. Em dashes were converted "
                   "and heading levels shifted. Nothing else was changed.")


def clean(text):
    """Normalize dashes and demote seat headings under the transcript's structure."""
    text = re.sub(r"\s+—\s+", ", ", text).replace("—", ", ").replace("–", "-")
    text = re.sub(r"```json.*?```\s*", "", text, flags=re.S)
    text = re.sub(r"^#\s.*\n", "", text, count=1)
    return re.sub(r"^(#{2,4})\s", lambda m: "#" * min(len(m[1]) + 2, 6) + " ", text, flags=re.M)


def transcript():
    parts = []
    for n, title in ROUNDS:
        parts.append(f"## Round {n}: {title}\n")
        for slug, name in SEATS:
            body = clean((ROOT / "rounds" / f"r{n}-{slug}.md").read_text())
            parts.append(f"### Round {n}, {name}\n\n{body.strip()}\n")
    return "\n".join(parts)


def build_report():
    body = (ROOT / "report-body.md").read_text()
    trans = transcript()
    (ROOT / "hood-vs-bull.md").write_text(f"{body}\n---\n\n# Full transcript\n\n{TRANSCRIPT_NOTE}\n\n{trans}")
    md = lambda s: markdown.markdown(s, extensions=["tables", "sane_lists", "toc"])
    rounds_html = ""
    for n, title in ROUNDS:
        seats = ""
        for slug, name in SEATS:
            seat = clean((ROOT / "rounds" / f"r{n}-{slug}.md").read_text())
            seats += f"<details><summary>{name}</summary><div>{md(seat)}</div></details>"
        rounds_html += f"<h3>Round {n}: {title}</h3>{seats}"
    def inline(m):
        data = base64.b64encode((ROOT / m[1]).read_bytes()).decode()
        return f'src="data:image/png;base64,{data}"'
    html = f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>HOOD vs BULL: the full debate</title>
<style>
:root{{color-scheme:dark}}*{{box-sizing:border-box}}
body{{margin:0;background:{SURFACE};color:{INK2};font:17px/1.65 {FONT}}}
main{{max-width:940px;margin:auto;padding:48px 24px 96px}}
h1{{color:{INK};font-size:44px;line-height:1.1;letter-spacing:-.02em;margin:0 0 16px}}
h2{{color:{INK};font-size:28px;margin:56px 0 16px;padding-top:24px;border-top:1px solid {LINE}}}
h3{{color:{INK};font-size:20px;margin:32px 0 12px}}h4,h5,h6{{color:{INK};margin:24px 0 8px}}
strong{{color:{INK}}}a{{color:#6db3f2}}img{{width:100%;border-radius:12px;margin:24px 0;display:block}}
.t{{overflow-x:auto}}table{{border-collapse:collapse;width:100%;margin:16px 0;font-size:15px;font-variant-numeric:tabular-nums}}
th{{text-align:left;color:{MUTED};font-weight:600;border-bottom:1px solid {LINE};padding:8px 12px 8px 0}}
td{{border-bottom:1px solid {CARD};padding:9px 12px 9px 0;vertical-align:top}}
code{{background:{CARD};padding:1px 5px;border-radius:4px;font-size:.88em}}
details{{background:{CARD};border-radius:8px;margin:8px 0;padding:12px 16px}}summary{{color:{INK};font-weight:600;cursor:pointer}}
</style></head><body><main>{re.sub(r"(<table>.*?</table>)", r'<div class="t">\1</div>', md(body), flags=re.S)}
<h2>Full transcript</h2><p>{TRANSCRIPT_NOTE}</p>{rounds_html}</main></body></html>"""
    (ROOT / "hood-vs-bull.html").write_text(re.sub(r'src="(infographic[^"]+)"', inline, html))


def page(width, height, inner):
    return f"""<!doctype html><html><head><meta charset="utf-8"><style>
*{{box-sizing:border-box}}html,body{{margin:0;background:{SURFACE}}}
body{{width:{width}px;min-height:{height}px;padding:56px 56px 36px;color:{INK};font:20px/1.35 {FONT};font-variant-numeric:tabular-nums}}
h1{{font-size:64px;line-height:1.02;letter-spacing:-.025em;margin:0 0 12px}}
.sub{{color:{INK2};font-size:22px;margin-bottom:30px}}
h2{{font-size:17px;color:{MUTED};letter-spacing:.09em;text-transform:uppercase;margin:0 0 14px;font-weight:700}}
.card{{background:{CARD};border-radius:14px;padding:24px 26px}}
.grid{{display:grid;gap:18px}}.foot{{color:{MUTED};font-size:15px;margin-top:20px}}
svg text{{font-family:{FONT};font-variant-numeric:tabular-nums;paint-order:stroke;stroke:{CARD};stroke-width:4px}}
.sw{{display:inline-block;width:14px;height:14px;border-radius:4px;margin-right:8px;vertical-align:-1px}}
</style></head><body>{inner}</body></html>"""


def legend():
    return (f'<span style="color:{INK2};font-size:18px"><span class="sw" style="background:{HOOD}"></span>HOOD'
            f'&nbsp;&nbsp;&nbsp;<span class="sw" style="background:{BULL}"></span>BULL</span>')


def score_rows(scores):
    cats = [("stock", "Stock and tape"), ("product", "Product"), ("future", "Future"), ("valuation", "Valuation")]
    mean = lambda t, c: sum(s["scores"][t][c] for s in scores) / len(scores)
    out, y = "", 8
    for key, label in cats:
        h, b = mean("HOOD", key), mean("BULL", key)
        win = "HOOD" if h > b else "BULL"
        out += f'<text x="0" y="{y+26}" fill="{INK}" font-size="20">{label}</text>'
        out += f'<text x="0" y="{y+50}" fill="{MUTED}" font-size="16">{win} wins</text>'
        for i, (v, col, name) in enumerate(((h, HOOD, "HOOD"), (b, BULL, "BULL"))):
            yy = y + 6 + i * 27
            w = v / 10 * 300
            out += f'<rect x="170" y="{yy}" width="{w:.0f}" height="20" rx="4" fill="{col}"/>'
            out += f'<text x="{170+w+10:.0f}" y="{yy+16}" fill="{INK}" font-size="17">{v:.1f}</text>'
        y += 72
    return f'<svg width="100%" viewBox="0 0 520 {y}">{out}</svg>'


def dumbbell(scores):
    spot = {"HOOD": 80.91, "BULL": 4.92}
    avg = lambda t, c, i: sum(s["scenarios"][t][c][i] for s in scores) / len(scores)
    x0, x1 = 90, 950
    scale = lambda pct: x0 + (pct + 60) / 170 * (x1 - x0)
    out = ""
    for tick in (-50, -25, 0, 25, 50, 75, 100):
        x = scale(tick)
        out += f'<line x1="{x:.0f}" x2="{x:.0f}" y1="10" y2="196" stroke="{LINE if tick else MUTED}" stroke-width="{1 if tick else 2}"/>'
        out += f'<text x="{x:.0f}" y="218" fill="{MUTED}" font-size="16" text-anchor="middle">{f"{tick:+d}" if tick else "0"}%</text>'
    for i, (t, col) in enumerate((("HOOD", HOOD), ("BULL", BULL))):
        y = 58 + i * 92
        pts = {c: (avg(t, c, 0), avg(t, c, 1)) for c in ("bear", "base", "bull")}
        pct = {c: (pts[c][0] / spot[t] - 1) * 100 for c in pts}
        out += f'<text x="0" y="{y+7}" fill="{INK}" font-size="22" font-weight="700">{t}</text>'
        out += f'<line x1="{scale(pct["bear"]):.0f}" x2="{scale(pct["bull"]):.0f}" y1="{y}" y2="{y}" stroke="{col}" stroke-width="4"/>'
        for c in pts:
            x = scale(pct[c])
            out += f'<circle cx="{x:.0f}" cy="{y}" r="9" fill="{col}" stroke="{CARD}" stroke-width="2"/>'
            out += f'<text x="{x:.0f}" y="{y-20}" fill="{INK}" font-size="18" text-anchor="middle">${pts[c][0]:.2f}</text>'
            out += f'<text x="{x:.0f}" y="{y+32}" fill="{MUTED}" font-size="15" text-anchor="middle">{c} {pts[c][1]+0.001:.0f}%</text>'
    return f'<svg width="100%" viewBox="0 0 960 226">{out}</svg>'


def infographic_1(scores):
    picks = sum(s["pick"] == "BULL" for s in scores)
    dots = "".join(f'<span style="display:inline-block;width:44px;height:44px;border-radius:50%;margin-right:8px;'
                   f'background:{BULL if s["pick"]=="BULL" else HOOD}"></span>' for s in scores)
    rows = [("EV / annualized revenue", "12.2x", "2.5x"), ("EV / adj EBITDA or op profit", "21.6x", "7.9x"),
            ("Earnings multiple, stock comp expensed", "~34x", "~26x"), ("EV per funded account", "$2,430", "$386"),
            ("Same-quarter revenue growth (Q2)", "+32%", "+51%"), ("Funded accounts", "28.7M", "5.13M"),
            ("Customer assets", "$396B", "$28.5B")]
    trs = "".join(f'<tr><td style="padding:7px 0;color:{INK2};border-top:1px solid {LINE}">{a}</td>'
                  f'<td style="text-align:right;padding-left:18px;white-space:nowrap;border-top:1px solid {LINE}">{b}</td>'
                  f'<td style="text-align:right;padding-left:18px;white-space:nowrap;border-top:1px solid {LINE}">{c}</td></tr>' for a, b, c in rows)
    return page(1080, 1350, f"""
<h1>HOOD has the business.<br>BULL has the price.</h1>
<div class="sub">Robinhood vs Webull. 4 rounds, 3 bulls, 3 bears. Close of 11/6/26: HOOD $80.91, BULL $4.92.</div>
<div class="grid" style="grid-template-columns:1fr 1fr">
 <div class="card"><h2>The panel's vote</h2>{dots}
  <div style="font-size:42px;font-weight:800;margin-top:12px">{picks} to {len(scores)-picks} for BULL</div>
  <div style="color:{INK2};margin-top:6px">Average conviction {sum(s['conviction'] for s in scores)/len(scores):.1f} of 10. Median expected value: BULL +8.1%, HOOD +0.8%.</div></div>
 <div class="card"><h2>The moderator's call</h2>
  <div style="font-size:42px;font-weight:800">Wait for 11/19</div>
  <div style="color:{INK2};margin-top:6px">Nobody has seen a post-China-report deposit number. A 7-point edge doesn't pay for skipping a free read 13 days out. Forced today: HOOD.</div></div>
</div>
<div class="grid" style="grid-template-columns:1fr 1fr;margin-top:18px">
 <div class="card"><h2>Who wins each category</h2>{score_rows(scores)}<div style="margin-top:4px">{legend()}</div></div>
 <div class="card"><h2>The numbers</h2><table style="width:100%;border-collapse:collapse;font-size:18px">
  <tr><td></td><td style="text-align:right;color:{MUTED};padding-bottom:8px">HOOD</td><td style="text-align:right;color:{MUTED};padding-bottom:8px">BULL</td></tr>{trs}</table></div>
</div>
<div class="card" style="margin-top:18px"><h2>Same downside, twice the upside. 12-month average, % from Friday</h2>{dumbbell(scores)}</div>
<div class="foot">Scenario prices and scores are panel judgments, averaged across six seats. BULL fundamentals are Q2 2026. Analysis, not personal advice.</div>""")


def line_chart():
    data = json.loads((ROOT / "prices.json").read_text())
    W, H, L, R, T, B = 960, 340, 44, 142, 12, 34
    d0 = date.fromisoformat(data["HOOD"][0][0])
    d1 = date.fromisoformat(data["HOOD"][-1][0])
    days = (d1 - d0).days
    sx = lambda d: L + (date.fromisoformat(d) - d0).days / days * (W - L - R)
    lo, hi = 20, 120
    sy = lambda v: T + (hi - v) / (hi - lo) * (H - T - B)
    out = ""
    for tick in range(20, 121, 20):
        out += f'<line x1="{L}" x2="{W-R}" y1="{sy(tick):.1f}" y2="{sy(tick):.1f}" stroke="{LINE if tick != 100 else MUTED}"/>'
        out += f'<text x="{L-8}" y="{sy(tick)+5:.1f}" fill="{MUTED}" font-size="15" text-anchor="end">{tick}</text>'
    for mo, label in (("2026-01-01", "Jan"), ("2026-03-01", "Mar"), ("2026-05-01", "May"), ("2026-07-01", "Jul"), ("2026-09-01", "Sep"), ("2026-11-01", "Nov")):
        out += f'<text x="{sx(mo):.0f}" y="{H-10}" fill="{MUTED}" font-size="15" text-anchor="middle">{label}</text>'
    ends = {}
    for tkr, col, w in (("SPY", SPY, 2), ("HOOD", HOOD, 3), ("BULL", BULL, 3)):
        s = data[tkr]
        base = s[0][1]
        pts = " ".join(f"{sx(d):.1f},{sy(v/base*100):.1f}" for d, v in s)
        out += f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linejoin="round"/>'
        ends[tkr] = s[-1][1] / base * 100
        ex = sx(s[-1][0])
        out += f'<circle cx="{ex:.1f}" cy="{sy(ends[tkr]):.1f}" r="5" fill="{col}" stroke="{CARD}" stroke-width="2"/>'
    nudge = {"SPY": 0, "HOOD": -9, "BULL": 9}
    for tkr in ends:
        out += (f'<text x="{W-R+12}" y="{sy(ends[tkr])+6+nudge[tkr]:.1f}" fill="{INK}" font-size="17" font-weight="700">'
                f'{tkr} {ends[tkr]-100:+.0f}%</text>')
    return f'<svg width="100%" viewBox="0 0 {W} {H}">{out}</svg>'


def return_bars():
    rows = [("BULL", -33.9, BULL), ("HOOD", -30.0, HOOD), ("COIN", -26.3, SPY), ("IBKR", -19.7, SPY),
            ("SPY", -5.9, SPY), ("SCHW", -4.4, SPY), ("SOFI", 1.8, SPY)]
    x0 = 150
    s = lambda v: x0 + (v + 36) / 40 * 300
    out = f'<line x1="{s(0):.0f}" x2="{s(0):.0f}" y1="0" y2="{len(rows)*40}" stroke="{MUTED}"/>'
    for i, (t, v, col) in enumerate(rows):
        y = i * 40 + 6
        a, b = sorted((s(v), s(0)))
        out += f'<text x="0" y="{y+19}" fill="{INK}" font-size="19">{t}</text>'
        out += f'<rect x="{a:.0f}" y="{y}" width="{b-a:.0f}" height="26" rx="4" fill="{col}"/>'
        anchor = (s(0) + 8, "start")
        out += f'<text x="{anchor[0]:.0f}" y="{y+19}" fill="{INK}" font-size="18">{v:+.1f}%</text>' if v < 0 else f'<text x="{b+8:.0f}" y="{y+19}" fill="{INK}" font-size="18">{v:+.1f}%</text>'
    return f'<svg width="100%" viewBox="0 0 530 {len(rows)*40+4}">{out}</svg>'


def infographic_2():
    steps = [("12/7", "BULL class action", "Lead plaintiff deadline"),
             ("11/19", "BULL Q3 print", "Revenue ~$222M is expected. October deposits and accounts decide it."),
             ("12/30", "BULL guarantee", "$60M on 12.29M shares. Implied average $4.88, Friday close $4.92."),
             ("~Feb", "HOOD Q4 print", "Net deposits vs the 20% target. Is provision growth flattening?")]
    steps = [steps[1], steps[0], steps[2], steps[3]]
    tl = "".join(f'<div style="display:grid;grid-template-columns:82px 1fr;padding:10px 0;border-top:1px solid {LINE}">'
                 f'<div style="font-weight:800;font-size:24px">{a}</div><div><b>{b}</b><br><span style="color:{INK2};font-size:18px">{c}</span></div></div>'
                 for a, b, c in steps)
    killed = [("Vendor EV/revenue of 1.13x on BULL", "Nets customer cash. It's about 2.5x."),
              ("\"BULL growing 4x faster\"", "Same-quarter: +51% vs +32%."),
              ("Rothera a \"top-three DCM\"", "The cited source never says it."),
              ("\"Tape is stabilizing\"", "VIX 25.64, term structure inverted."),
              ("Director \"insider buying\" $35M", "Fund-level, ownership disclaimed.")]
    kl = "".join(f'<div style="padding:9px 0;border-top:1px solid {LINE}"><b>{a}</b><br><span style="color:{INK2};font-size:18px">{b}</span></div>' for a, b in killed)
    return page(1080, 1350, f"""
<h1>Same crash.<br>Different problems.</h1>
<div class="sub">Both names sold off about 30% in a month. What's underneath isn't the same.</div>
<div class="card"><h2>12 months, indexed to 100 on 11/7/25</h2>{line_chart()}</div>
<div class="grid" style="grid-template-columns:1fr 1fr;margin-top:18px">
 <div class="card"><h2>10/6 to 11/5 close</h2>{return_bars()}
  <div style="color:{INK2};font-size:18px;margin-top:6px">IBKR, with no scandal, is the sector's clean number. Both fell 10 to 14 points past it.</div></div>
 <div class="card"><h2>What each one must prove</h2>
  <div style="padding-bottom:12px"><b>HOOD: the growth is worth 34x.</b><br><span style="color:{INK2};font-size:18px">Event revenue per contract 1.18c, 1.15c, 1.05c. Crypto -55%. A 30% activity drop cuts annualized adj EPS about 36%.</span></div>
  <div style="border-top:1px solid {LINE};padding-top:12px"><b>BULL: customers didn't leave.</b><br><span style="color:{INK2};font-size:18px">863 staff, 62% of the workforce, in China. $4.2M FINRA fine. Rivals offered 3% to take its accounts. All five committee asks start "Congress should."</span></div></div>
</div>
<div class="grid" style="grid-template-columns:1fr 1fr;margin-top:18px">
 <div class="card"><h2>The dates that decide it</h2>{tl}</div>
 <div class="card"><h2>Killed by the checks</h2>{kl}</div>
</div>
<div class="foot">Prices and returns recomputed from daily closes. BULL's figures for accounts and growth are Q2 2026. Analysis, not personal advice.</div>""")


if __name__ == "__main__":
    scores = json.loads((ROOT / "r4-scores.json").read_text())
    (ROOT / "infographic-1-scoreboard.html").write_text(infographic_1(scores))
    (ROOT / "infographic-2-tape.html").write_text(infographic_2())
    subprocess.run(["node", str(ROOT / "render.mjs")], check=True)
    build_report()
