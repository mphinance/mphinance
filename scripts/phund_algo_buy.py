#!/usr/bin/env python3
"""
phund_algo_buy.py — 5-minute entry-trigger + 4% sizing engine for The Phund Presidency.

This is the DETERMINISTIC brain of the daily algo-buy. It does NOT touch IBKR or
place anything. The agent (Claude) feeds it the 5m OHLCV bars it pulled via the
IBKR MCP, plus the account net-liq, and this script returns a JSON decision:
whether the 5m chart says "go" right now, and exactly how many (fractional)
shares a 4% allocation buys. The agent then STAGES that order via
create_order_instruction (which only deep-links an order for the human to
submit — nothing auto-executes).

THE TRIGGER — "momentum-pullback reclaim" on the 5m, matching Mike's edge:
  1. Trend up:   EMA9 > EMA20 on the 5m (intraday momentum is up).
  2. Pullback:   price dipped to/below EMA9 within the last `pullback_lookback`
                 closed bars (it pulled back to support).
  3. Reclaim:    the latest CLOSED bar closes back ABOVE EMA9 and above the
                 previous bar's high (the dip got bought — confirmation).
  4. No chase:   latest close is not more than `max_ext_pct` above EMA9
                 (don't buy extended; wait for the next pullback instead).
A regime gate (VIX > vix_max) can veto everything — matches the article's rule.

SIZING:
  target_$ = net_liq * alloc_pct      (default 4%)
  qty      = target_$ / last_price    (fractional, rounded to 4 dp — IBKR fractional)
  limit    = last_price * (1 + slip)  (marketable-limit buffer, default +0.10%)

USAGE:
  echo '<bars-json>' | python3 scripts/phund_algo_buy.py \
      --ticker CECO --net-liq 1619 --last 81.10 [--alloc 0.04] [--vix 18] [--dry-run]

  bars-json: JSON list of {"o","h","l","c","v"} oldest→newest, OR the raw IBKR
  get_price_history payload (a dict with a "bars"/"data"/"prices" list); the
  parser is lenient about key names (open/o, high/h, close/c, ...).

OUTPUT: a single JSON object:
  {"signal":"BUY"|"WAIT","ticker",...,"qty","limit_price","target_dollars",
   "reasons":[...], "checks":{...}}
"""
from __future__ import annotations

import argparse
import json
import sys


def ema(values: list[float], span: int) -> list[float]:
    """Iterative EMA seeded with the first value. Returns a series same length as input."""
    if not values:
        return []
    alpha = 2.0 / (span + 1.0)
    out = [values[0]]
    for v in values[1:]:
        out.append(alpha * v + (1 - alpha) * out[-1])
    return out


def _num(d: dict, *keys):
    for k in keys:
        if k in d and d[k] is not None:
            return float(d[k])
    return None


def parse_bars(raw) -> list[dict]:
    """Accept a list of bars or a raw IBKR payload; normalize to [{o,h,l,c,v}]."""
    if isinstance(raw, dict):
        for key in ("bars", "data", "prices", "ohlcv", "candles"):
            if isinstance(raw.get(key), list):
                raw = raw[key]
                break
        else:
            raise ValueError("dict payload has no bars/data/prices list")
    bars = []
    for b in raw:
        o = _num(b, "o", "open", "Open")
        h = _num(b, "h", "high", "High")
        low = _num(b, "l", "low", "Low")
        c = _num(b, "c", "close", "Close")
        v = _num(b, "v", "volume", "Volume") or 0.0
        if c is None:
            continue
        bars.append({"o": o if o is not None else c,
                     "h": h if h is not None else c,
                     "l": low if low is not None else c,
                     "c": c, "v": v})
    return bars


def decide(bars: list[dict], *, ticker: str, net_liq: float, last: float,
           alloc: float = 0.04, vix: float | None = None, vix_max: float = 25.0,
           ema_fast: int = 9, ema_slow: int = 20, pullback_lookback: int = 4,
           max_ext_pct: float = 0.006, slip: float = 0.001,
           grab_below: float | None = None, allow_breakout: bool = False,
           breakout_lookback: int = 6, run_max_ext: float = 0.015) -> dict:
    reasons: list[str] = []
    checks: dict = {}
    target_dollars = round(net_liq * alloc, 2)
    qty = round(target_dollars / last, 4) if last > 0 else 0.0
    limit_price = round(last * (1 + slip), 2)

    base = {
        "ticker": ticker, "last_price": last, "net_liq": net_liq,
        "alloc_pct": alloc, "target_dollars": target_dollars,
        "qty": qty, "limit_price": limit_price, "order_type": "LIMIT",
        "time_in_force": "DAY", "side": "BUY",
    }

    # Regime gate
    if vix is not None and vix > vix_max:
        checks["vix_gate"] = f"VIX {vix} > {vix_max} — risk-off veto"
        return {**base, "signal": "WAIT", "reasons": [f"VIX {vix} above {vix_max}: stand down today"], "checks": checks}

    # PRICE GRAB — we hit our target entry. Buy at/under the line regardless of
    # the candle (price is price). Limit sits at the target so we never pay above it.
    if grab_below is not None and last <= grab_below:
        checks["price_grab"] = {"last": last, "target": grab_below, "ok": True}
        return {**base, "signal": "BUY", "limit_price": round(grab_below, 2),
                "reasons": [f"price ${last:.2f} at/under target ${grab_below:.2f} — grabbing the entry"],
                "checks": checks}

    need = max(ema_slow + pullback_lookback + 1, ema_fast + 2)
    if len(bars) < need:
        return {**base, "signal": "WAIT",
                "reasons": [f"Not enough 5m bars yet ({len(bars)}/{need}) — let the session build"],
                "checks": {"bars": len(bars)}}

    closes = [b["c"] for b in bars]
    lows = [b["l"] for b in bars]
    e_fast = ema(closes, ema_fast)
    e_slow = ema(closes, ema_slow)

    last_close = closes[-1]
    prev_high = bars[-2]["h"]
    f_now, s_now, f_prev = e_fast[-1], e_slow[-1], e_fast[-2]

    # 1) trend up
    trend_up = f_now > s_now
    checks["trend_up"] = {"ema_fast": round(f_now, 4), "ema_slow": round(s_now, 4), "ok": trend_up}
    # 2) pullback: any of the last N closed bars (excluding the latest) touched/below ema_fast
    window = range(len(closes) - 1 - pullback_lookback, len(closes) - 1)
    pulled_back = any(lows[i] <= e_fast[i] for i in window if i >= 0)
    checks["pullback"] = {"lookback": pullback_lookback, "ok": pulled_back}
    # 3) reclaim: latest close back above ema_fast AND above previous bar high
    reclaim = (last_close > f_now) and (last_close > prev_high)
    checks["reclaim"] = {"close": round(last_close, 4), "prev_high": round(prev_high, 4),
                         "ema_fast": round(f_now, 4), "ok": reclaim}
    # 4) not extended
    ext = (last_close - f_now) / f_now if f_now else 0.0
    not_extended = ext <= max_ext_pct
    checks["not_extended"] = {"ext_pct": round(ext * 100, 3), "max_pct": max_ext_pct * 100, "ok": not_extended}

    if trend_up and pulled_back and reclaim and not_extended:
        reasons.append(f"5m EMA{ema_fast}>EMA{ema_slow} (momentum up)")
        reasons.append("pulled back to EMA and reclaimed it (dip bought)")
        reasons.append(f"close {last_close:.2f} > prior bar high {prev_high:.2f}")
        reasons.append(f"only +{ext*100:.2f}% over EMA{ema_fast} (not chasing)")
        return {**base, "signal": "BUY", "reasons": reasons, "checks": checks}

    # BREAKOUT / RUN GRAB — it didn't dip back to our price, but it's clearly
    # running: trend up, reclaimed, AND making a new high vs the last few bars.
    # Grab it (even above target) so we don't miss the move — but not if it's
    # already gone vertical (run_max_ext sanity cap).
    if allow_breakout:
        win = range(max(0, len(bars) - 1 - breakout_lookback), len(bars) - 1)
        recent_high = max((bars[i]["h"] for i in win), default=0.0)
        new_high = last_close > recent_high
        running = trend_up and reclaim and new_high and ext <= run_max_ext
        checks["breakout"] = {"recent_high": round(recent_high, 4), "new_high": new_high,
                              "ext_pct": round(ext * 100, 3), "cap_pct": run_max_ext * 100, "ok": running}
        if running:
            reasons.append(f"BREAKOUT: EMA{ema_fast}>EMA{ema_slow}, reclaimed, new high {last_close:.2f} > {recent_high:.2f}")
            reasons.append(f"running (+{ext*100:.2f}% over EMA, under {run_max_ext*100:.1f}% cap) — grabbing before it leaves")
            return {**base, "signal": "BUY", "reasons": reasons, "checks": checks}

    # explain the miss
    if not trend_up:
        reasons.append(f"EMA{ema_fast} not above EMA{ema_slow} yet — no intraday momentum")
    if not pulled_back:
        reasons.append("no recent pullback to EMA — would be chasing")
    if trend_up and pulled_back and not reclaim:
        reasons.append("hasn't reclaimed EMA / prior-bar high yet — waiting for confirmation")
    if reclaim and not not_extended:
        reasons.append(f"reclaimed but +{ext*100:.2f}% extended over EMA — wait for next pullback")
    return {**base, "signal": "WAIT", "reasons": reasons, "checks": checks}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--ticker", required=True)
    ap.add_argument("--net-liq", type=float, required=True)
    ap.add_argument("--last", type=float, required=True, help="latest/snapshot price for sizing")
    ap.add_argument("--alloc", type=float, default=0.04)
    ap.add_argument("--vix", type=float, default=None)
    ap.add_argument("--vix-max", type=float, default=25.0)
    ap.add_argument("--grab-below", type=float, default=None,
                    help="buy immediately if last price is at/under this target (e.g. 80)")
    ap.add_argument("--allow-breakout", action="store_true",
                    help="also buy if it's running: trend up + reclaim + new high (even above target)")
    ap.add_argument("--dry-run", action="store_true", help="cosmetic; this script never trades regardless")
    args = ap.parse_args()

    raw = sys.stdin.read().strip()
    if not raw:
        print(json.dumps({"signal": "WAIT", "reasons": ["no bars on stdin"]}))
        return 0
    bars = parse_bars(json.loads(raw))
    out = decide(bars, ticker=args.ticker, net_liq=args.net_liq, last=args.last,
                 alloc=args.alloc, vix=args.vix, vix_max=args.vix_max,
                 grab_below=args.grab_below, allow_breakout=args.allow_breakout)
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
