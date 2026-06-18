# AMZN — Five-Lens Distribution Setup Into CPI

**Date:** 2026-06-09 (prices ~15-min delayed, intraday)
**Ticker:** AMZN · last **$243.65** (−0.64%)
**Thesis:** Coiled on the floor of a descending channel (~$243) into a binary CPI print, with five *independent* data sources all reading distribution. Bearish lean by weight of evidence — but it defended the floor today, so the print is the referee.

---

## TL;DR

AMZN is sitting exactly on the lower rail of a short-term descending channel (a pullback inside its larger 2026 uptrend) right as a CPI release looms. What makes it notable isn't any single signal — it's that **price structure, today's tape, options flow, institutional positioning, and short interest are all pointing the same direction at the same time.** That kind of agreement across unrelated datasets is rare and is the whole point of a convergence read.

---

## The five lenses (all bearish / distribution)

| Lens | Reading | Source |
|---|---|---|
| **Price structure** | On/defending the ~$243 channel floor; broke to $237 intraday and recovered. Descending channel, ~−1.7%/wk, rails ~$243–$269. | Daily-bar regression (Tradier `markets/history`-style) |
| **Today's tape** | Failed-rally reversal: opened $247.68, ran to $250.43, dumped to $237.00, closed $243.65. −0.64% on a ~5.5% range. | IBKR live snapshot |
| **Options flow** | Put premium **$73.3M vs $40.6M calls = 1.8×**, up from 1.3× the prior day — bearish positioning *accelerating*. | TraderDaddy Pro unusual-activity engine |
| **Institutional** | Net **selling** for weeks — funds distributing. | TickerTrace ETF/fund flow |
| **Short interest** | **+14.7% MoM**; shorts added ~13.4M shares to 104.3M short, 2.62 days-to-cover (May-15 settlement). | FINRA Consolidated Short Interest |

Supporting detail: option *volume* relative to baseline confirms the shift — calls ran 443K vs a 607K average (cold), puts 256K vs a 240K average (hot). Raw count looks call-heavy; the dollars and the relative shift are bearish. IV sits mid-range (~31.8% annualized, ~45th percentile) — room to expand on a surprise.

---

## Today's price action, read literally

- Gapped/opened **up** ($247.68 vs $245.22 prior close), tagged **$250.43**, then got sold all the way to **$237.00** (−3.4%) before clawing back to **$243.65**.
- That's a classic **failed-rally / outside reversal**: green open, rejected high, red close. The signature of supply hitting strength.
- The $237 print was an *intraday break* of the channel floor that **got bought back** — so dip-buyers defended the line and it closed right back on the rail. It's coiling on support into the catalyst, not breaking down (yet).
- Volume ~31M, roughly 70% of the 90-day average — a wide-range day on unremarkable volume, i.e. indecision/churn ahead of the number.

---

## The CPI playbook — levels that matter

- **$237.00** — today's defended low and the *real* breakdown trigger. A hot print that loses it → channel breaks, continuation lower.
- **$243** — the rail / pivot it's resting on right now.
- **$250.43** — today's high / bullish invalidation. A cool print + reclaim of $250 = the relief bounce, and the $237 dip-buyers get paid.

Net: bearish lean by weight of evidence, but it held the floor today, so CPI resolves it. The disciplined version of the long ("buy the $243 dip") only works on a *confirmed* hold of $237 + a cooperative print — otherwise it's catching a knife into a coin flip against five bearish signals.

---

## The meta-point (why this matters beyond AMZN)

Every one of those five lenses came from a *different* dataset, pulled by hand across separate tools. Three of them — the channel math (on existing Tradier history), the institutional flow (TickerTrace), and the FINRA short interest — already live inside TraderDaddy Pro's own data layer. The thing done manually here is a **convergence screener**: run all the lenses nightly, surface the names where N independent sources agree (distribution *or* accumulation), and you've turned a multi-tab manual read into a single signal. AMZN today is what that signal would have flagged.

*Not financial advice — a data read. Levels and positioning are for analysis, not a recommendation.*
