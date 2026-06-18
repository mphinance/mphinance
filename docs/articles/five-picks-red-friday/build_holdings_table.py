#!/usr/bin/env python3
"""
Render a live Momentum Phund holdings snapshot (pulled from Interactive Brokers
on 2026-06-07) as a standalone PNG for Substack, styled to match the TickerTrace
research tables (see ../crwv-awesomeness/build_tables.py) pixel-for-pixel.
"""
from playwright.sync_api import sync_playwright
import pathlib

OUT = pathlib.Path(__file__).parent

CAPTION = "The Momentum Phund — live holdings, Sunday Jun 7 2026"
HEADERS = ["Ticker", "Qty", "Avg cost", "Last", "Mkt value", "Unreal. P&L"]

# (ticker, sub, qty, avg, last, mktval, pnl)  pnl as float for coloring
ROWS = [
    ("CECO", "Day-1 Phund buy · in office", "1", "$80.47", "$77.00", "$77.00", -3.47),
    ("EBAY", "gamma-flip setup, long > $109.09", "1", "$110.31", "$109.31", "$109.31", -1.00),
    ("KMI", "the gas-pump dividend machine", "3", "$35.06", "$31.68", "$95.04", -10.15),
    ("ONDS", "the lone green name", "10", "$9.66", "$10.24", "$102.40", +5.78),
    ("VBIL", "0–3mo T-bill ETF · parked cash", "4", "$75.74", "$75.51", "$302.04", -0.90),
    ("XLV", "healthcare ballast", "1", "$150.43", "$152.50", "$152.50", +2.07),
]

# Footer totals
NET_LIQ = "$1,598.37"
POS_VAL = "$838.29"
CASH = "$760.08"
TOTAL_PNL = -7.67


def pnl_cell(v):
    cls = "pos" if v >= 0 else "neg"
    sign = "+" if v >= 0 else "−"
    return f'<td class="{cls}">{sign}${abs(v):.2f}</td>'


def main():
    trs = []
    for tkr, sub, qty, avg, last, mv, pnl in ROWS:
        trs.append(
            f"<tr><td><strong>{tkr}</strong><span class='sub'>{sub}</span></td>"
            f"<td>{qty}</td><td>{avg}</td><td>{last}</td><td>{mv}</td>{pnl_cell(pnl)}</tr>"
        )
    foot_cls = "pos" if TOTAL_PNL >= 0 else "neg"
    foot_sign = "+" if TOTAL_PNL >= 0 else "−"
    tfoot = (
        f"<tr class='tot'><td><strong>Net liq {NET_LIQ}</strong>"
        f"<span class='sub'>positions {POS_VAL} · cash {CASH}</span></td>"
        f"<td></td><td></td><td></td><td><strong>{POS_VAL}</strong></td>"
        f"<td class='{foot_cls}'><strong>{foot_sign}${abs(TOTAL_PNL):.2f}</strong></td></tr>"
    )
    ths = "".join(f"<th>{h}</th>" for h in HEADERS)
    card = f"""
    <div class="card">
      <div class="cap">{CAPTION}</div>
      <div class="twrap">
        <table>
          <thead><tr>{ths}</tr></thead>
          <tbody>{''.join(trs)}</tbody>
          <tfoot>{tfoot}</tfoot>
        </table>
      </div>
      <div class="src">Interactive Brokers · Momentum Phund · pulled 2026-06-07</div>
    </div>
    """
    css = """
* { box-sizing: border-box; margin: 0; padding: 0; }
body { background: #0a0f1e; font-family: ui-sans-serif, system-ui, -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; padding: 24px; }
.card { background: #111827; border: 1px solid #1f2937; border-radius: 12px; padding: 22px 24px; width: 760px; }
.cap { color: #00d4ff; font-size: 13px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.06em; margin-bottom: 14px; }
.twrap { overflow: hidden; border-radius: 8px; border: 1px solid #1f2937; }
table { width: 100%; border-collapse: collapse; font-size: 14px; }
thead { background: #0f172a; }
th { text-align: left; font-weight: 600; padding: 10px 12px; font-size: 11px; text-transform: uppercase; letter-spacing: 0.05em; color: #94a3b8; border-bottom: 1px solid #1f2937; white-space: nowrap; }
th:not(:first-child), td:not(:first-child) { text-align: right; font-variant-numeric: tabular-nums; }
td { padding: 10px 12px; color: #cbd5e1; border-bottom: 1px solid rgba(31,41,55,0.6); vertical-align: top; line-height: 1.4; white-space: nowrap; }
tbody tr:last-child td { border-bottom: none; }
tbody tr:nth-child(even) { background: rgba(26,35,51,0.25); }
tfoot td { padding: 11px 12px; border-top: 2px solid #1f2937; color: #e2e8f0; }
tr.tot { background: rgba(0,212,255,0.05); }
strong { color: #fff; font-weight: 700; }
.sub { display: block; color: #64748b; font-size: 11px; margin-top: 1px; font-weight: 400; }
.pos { color: #22c55e; }
.neg { color: #ef4444; }
.src { color: #475569; font-size: 10px; margin-top: 10px; font-family: ui-monospace, monospace; letter-spacing: 0.03em; }
"""
    html = f"<!doctype html><html><head><meta charset='utf-8'><style>{css}</style></head><body>{card}</body></html>"
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={"width": 840, "height": 700}, device_scale_factor=2)
        page.set_content(html, wait_until="networkidle")
        page.query_selector(".card").screenshot(path=str(OUT / "phund-holdings.png"))
        browser.close()
    print("wrote phund-holdings.png")


if __name__ == "__main__":
    main()
