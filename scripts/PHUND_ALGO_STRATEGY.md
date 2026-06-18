# Phund Presidency — 5m Algo-Buy Strategy

The deterministic entry engine for the daily one-stock pick. Code: `scripts/phund_algo_buy.py`.

## What it is
A **5-minute momentum-pullback-reclaim** entry trigger + **4% fractional sizing**, used to time
the intraday entry on the day's chosen Phund Presidency stock. It does **not** pick the stock
(that's `/stock-recap` + Mike) and it does **not** execute trades.

## Runtime / safety model
- The engine is pure Python — no broker access. It only emits a BUY/WAIT decision + sizing.
- Live execution path: the **agent** (Claude, in a session) pulls 5m bars via the IBKR MCP,
  runs the engine, and on BUY **stages** an order with `create_order_instruction`. That call
  only *deep-links* a staged order — **Mike taps submit in IBKR.** Nothing fires autonomously.
- A detached cron/script CANNOT reach the IBKR MCP, so the "loop" is an agent on a timer
  (ScheduleWakeup), checking every 5m during RTH while ARMED.

## The trigger (all must be true)
1. **Trend up** — 5m EMA9 > EMA20.
2. **Pullback** — price touched/dipped below EMA9 within the last 4 closed bars.
3. **Reclaim** — latest closed bar closes back above EMA9 **and** above the prior bar's high.
4. **Not extended** — latest close ≤ +0.6% above EMA9 (don't chase; wait for next pullback).

Regime gate: **VIX > 25 vetoes** the whole day (matches the published rule). EMAs are warmed
with prior-day 5m bars (fetch TWO_DAYS+) so the trigger can fire early in the session instead
of waiting ~2h for 25 fresh bars.

## Sizing
- `target_$ = net_liq × 4%` (≈ $65 on the current ~$1,619 book)
- `qty = target_$ / last_price` — fractional, 4 dp (IBKR fractional)
- Order: **LIMIT** at last × 1.001 (marketable buffer), **TIF = DAY**

## Re-election (the 8% rule)
Sizing here is for a *new* 4% entry. A name earning its second term (up to 8%) is a manual
top-up decision Mike makes; the engine sizes the initial 4% buy only.

## Daily loop (agent)
1. net_liq ← `get_account_summary`
2. contract_id ← `search_contracts` (cache per ticker)
3. bars ← `get_price_history` (FIVE_MINS, TWO_DAYS, outside_rth)
4. decision ← pipe bars into `phund_algo_buy.py --ticker … --net-liq … --last …`
5. BUY → `create_order_instruction` (LIMIT/DAY) → send Mike the deep-link → **stop for the day**
   WAIT → sleep 5m, repeat until trigger or market close.
