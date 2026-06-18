#!/usr/bin/env python3
"""
Render the CRWV conviction-brief tables exactly as they appear on the TickerTrace
research page (https://.../research/crwv-2026-06-06), then screenshot each one as a
standalone PNG for Substack (which does not render markdown tables).

Styling is lifted verbatim from etf-dashboard/components/markdown.tsx so the images
match the live site pixel-for-pixel: bg #111827, borders #1f2937, head bg #0f172a,
accent #00d4ff, slate-300/400 text, px-3 py-2.5 cells, uppercase tracking-wider heads.
"""
from playwright.sync_api import sync_playwright
import pathlib

OUT = pathlib.Path(__file__).parent

# Each entry: (filename, caption, header-cells, [rows]). A cell may be a tuple
# (text, "strong") to render bold/white like the site's <strong>.
def s(t):  # shorthand for a bold/white cell
    return (t, "strong")

TABLES = [
    (
        "table-1-fund-flows.png",
        "Share-count trend — 6 of 7 tracked funds are net buyers",
        ["Fund", "Jun 1", "Jun 5", "Δ shares (wk)", "Read"],
        [
            [s("AVLV") + ("Avantis Lg Cap Value",), "181,837", "270,224", s("+88,387"),
             "Aggressive accumulation — the conviction story"],
            [s("ARKK") + ("ARK Innovation",), "1,636,550", "1,649,472", "+12,922",
             "Trimmed near the high, bought back +11k on Jun 5"],
            [s("EGGY") + ("NestYield",), "26,215", "26,824", "+609", "Flat, then add Jun 5"],
            [s("EGGQ") + ("NestYield",), "16,388", "16,656", "+268", "Flat, then add Jun 5"],
            [s("BLOX") + ("NicholasX",), "28,674", "28,940", "+266", "One small add, now flat"],
            [s("FDRS") + ("Fidelity factor",), "6,891", "7,089", "+198", "Slow steady adds"],
            [s("ARKW") + ("ARK Next Gen",), "587,258", "582,344", "−4,914", "Only net seller — modest trim"],
        ],
    ),
    (
        "table-2-avlv-build.png",
        "The AVLV build: ~3.1x in ~2.5 weeks, heaviest adds into the drop",
        ["Date", "AVLV shares"],
        [
            ["2026-05-20", "86,358"],
            ["2026-05-22", "146,194"],
            ["2026-05-26", "162,194"],
            ["2026-05-28", "172,124"],
            ["2026-05-29", "178,527"],
            ["2026-06-01", "181,837"],
            ["2026-06-02", "182,481"],
            ["2026-06-03", s("259,174")],
            ["2026-06-04", "265,730"],
            ["2026-06-05", s("270,224")],
        ],
    ),
    (
        "table-3-backlog.png",
        "Customer concentration & the record $99.4B backlog",
        ["Customer", "Contract Value", "Duration", "Structure", "Backlog Share"],
        [
            ["Meta Platforms", s("$35.2B"), "to Dec 2032", "General corporate commitment", "~35.4%"],
            ["OpenAI", s("$22.4B"), "to May 2031", "Secured by $2.6B dedicated DDTL 3.0 facility", "~22.5%"],
            ["Microsoft", "Undisclosed", "Multi-year", "General corporate commitment", "~35.2%"],
            ["Jane Street", s("$6.0B"), "Multi-year", "+ $1.0B direct equity co-investment", "~6.0%"],
        ],
    ),
    (
        "table-4-q1-financials.png",
        "Q1 2026 financial reality check (reported May 7)",
        ["Metric", "Q1 2026", "Note"],
        [
            ["Revenue", s("$2.08B"), "+111.6% YoY; beat $1.97B consensus"],
            ["Adj. EBITDA", s("$1.16B"), "56.0% margin"],
            ["GAAP net loss", s("−$740M"), "vs. −$315M Q1’25"],
            ["Adj. operating income", "$21M", "1.0% margin, down from 17.0% (front-loaded deploy costs)"],
            ["GAAP EPS", s("−$1.40"), "missed −$0.91 (3rd-party trackers show −$1.11/−$1.12)"],
        ],
    ),
    (
        "table-5-debt-stack.png",
        "The $21.6B debt stack",
        ["Facility", "Face", "Rate", "Maturity", "Security"],
        [
            ["Blackstone/Magnetar", s("$7.50B"), "Floating (SOFR)", "~May 2029", "Senior secured; GPU collateral"],
            ["DDTL V (syndicated HPC)", s("$3.10B"), "SOFR + 4.50%", "~May 2031", "First syndicated GPU-backed DDTL"],
            ["DDTL V (OpenAI)", s("$2.60B"), "SOFR + 4.00%", "Aug 2030", "Non-recourse SPV; OpenAI take-or-pay"],
            ["Convertible Senior Notes", s("$3.50B"), "1.75%", "Oct 2032", "Unsecured; conv. @ $119.60"],
            ["Unsecured Senior Notes (tack-on)", s("$2.75B"), "9.75%", "Oct 2031", "Unsecured; issued @ 102"],
            ["DDTL 4.0", s("$8.50B"), "~5.90% fixed", "Delayed draw", "Investment-grade (A3/A-low)"],
        ],
    ),
]


def cell_html(cell):
    """A cell is a string, a (text,'strong') tuple, or a tuple of those concatenated."""
    if isinstance(cell, tuple):
        # could be ("text","strong") OR a concatenation like s("AVLV")+("sub",)
        parts = []
        i = 0
        items = list(cell)
        # flatten: pattern is [text, 'strong', maybe more text...]
        # We built s(t)=(t,'strong'); s("AVLV")+("sub",) => ("AVLV","strong","sub")
        out = []
        j = 0
        while j < len(items):
            if j + 1 < len(items) and items[j + 1] == "strong":
                out.append(f'<strong>{items[j]}</strong>')
                j += 2
            else:
                out.append(f'<span class="sub">{items[j]}</span>')
                j += 1
        return "".join(out)
    return cell


def table_html(caption, headers, rows):
    ths = "".join(f"<th>{h}</th>" for h in headers)
    trs = []
    for r in rows:
        tds = "".join(f"<td>{cell_html(c)}</td>" for c in r)
        trs.append(f"<tr>{tds}</tr>")
    return f"""
    <div class="card">
      <div class="cap">{caption}</div>
      <div class="twrap">
        <table>
          <thead><tr>{ths}</tr></thead>
          <tbody>{''.join(trs)}</tbody>
        </table>
      </div>
      <div class="src">TickerTrace · research/crwv-2026-06-06</div>
    </div>
    """


CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: #0a0f1e; font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; padding: 24px; }
.card { background: #111827; border: 1px solid #1f2937; border-radius: 12px; padding: 22px 24px; width: 920px; }
.cap { color: #00d4ff; font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 14px; }
.twrap { overflow: hidden; border-radius: 8px; border: 1px solid #1f2937; }
table { width: 100%; border-collapse: collapse; font-size: 14px; }
thead { background: #0f172a; }
th { text-align: left; font-weight: 600; padding: 10px 12px; font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: #94a3b8; border-bottom: 1px solid #1f2937; white-space: nowrap; }
td { padding: 10px 12px; color: #cbd5e1; border-bottom: 1px solid rgba(31,41,55,0.6); vertical-align: top; line-height: 1.45; }
tbody tr:last-child td { border-bottom: none; }
tbody tr:nth-child(even) { background: rgba(26,35,51,0.25); }
strong { color: #fff; font-weight: 700; }
.sub { display: block; color: #64748b; font-size: 11px; margin-top: 1px; }
.src { color: #475569; font-size: 10px; margin-top: 10px; font-family: ui-monospace, monospace; letter-spacing: 0.03em; }
"""


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 1000, "height": 800}, device_scale_factor=2)
        for fname, caption, headers, rows in TABLES:
            html = f"<!doctype html><html><head><meta charset='utf-8'><style>{CSS}</style></head><body>{table_html(caption, headers, rows)}</body></html>"
            page.set_content(html, wait_until="networkidle")
            card = page.query_selector(".card")
            card.screenshot(path=str(OUT / fname))
            print("wrote", fname)
        browser.close()


if __name__ == "__main__":
    main()
