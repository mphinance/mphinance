# Round 2 — Bull: Tape — Cross-Examination

## 1. "CFTC itself is now suing three other states... unsettled enough to make it to a courtroom, not resolved" (r1-bear-tape)

Source check: CFTC v. Illinois/Arizona/Connecticut (filed 4/2/26) was never alone — by 4/28/26 the CFTC had also sued New York and Wisconsin, five states total, all on federal preemption, and a sixth (Minnesota) followed 5/19/26 (Bloomberg Law, Sheppard Mullin, Pryor Cashman). More important than the count: the feds are winning. Third Circuit, *KalshiEX v. Flaherty* (4/6/26, 2-1), affirmed a preliminary injunction against New Jersey and found CFTC exclusive jurisdiction supports both field and conflict preemption. Arizona district court granted the CFTC's own preliminary injunction 5/5/26, its first outright win, barring the state from enforcing gambling law against prediction markets. One Ohio district court went the other way, so it's genuinely split and headed for SCOTUS review (Pryor Cashman) — but "unsettled" undersells that the regulator whose approval HOOD's event-contract business depends on is actively litigating for it and has already banked two wins. **Verdict: overstated.** The legal risk is real and binary at the margin, but bear-tape cites it as pure overhang without noting the scoreboard currently favors the operators.

## 2. "The Ho-Chunk Nation's RICO suit" (r1-bear-tape)

That characterization is stale. Judge Conley dismissed the RICO claim (Tribal Business News, reporting the ruling directly); the case proceeds on an IGRA tribal-gaming theory only, not racketeering. Calling it "the RICO suit" overstates what's actually still live against Robinhood and Kalshi. **Verdict: wrong**, on the label; the underlying IGRA exposure (discovery ordered, "likelihood of success" found on that claim per the same report) is real and I'm not disputing that part.

## 3. Credit-card delinquency "roughly 6% in Q3 2026 vs 2% at year-end 2025" (r1-bear-product, flagged there as unverified)

Checked the actual cited source (Panabee): it's an AI-generated writeup, by its own disclaimer "rarely edited... may contain errors, especially with numbers," and it's internally inconsistent in this very article (one section states the same figure as "2%, up from 2% to 6%"). The same outlet also reports Gold subscribers at 4.8M in a companion piece, against the company's own 5.2M (data pack). Neither 6-K nor the HOOD release in the data pack states a delinquency rate. **Verdict: unverifiable**, and the one source carrying it has a demonstrated track record of getting this company's numbers wrong.

## New evidence

The CFTC's own litigation docket above (Third Circuit ruling, Arizona injunction, state count) does not appear in any R1 file and cuts toward the bull case on event-contract durability.

## Errors on my own side

My R1 opening used the data pack's BULL gamma flip, $5.27, to argue spot sitting 7% below it was mechanically bullish on a reclaim. A fresh pull of the same TDPro ladder tonight shows the flip has moved to $4.69, with spot $4.92 now *above* it, not below — the opposite side of the pivot from what I argued. Gamma flip is a same-session-recomputed number, not a fixed level, and I cited it without re-checking; that undercuts the "reclaim forces dealer hedge-buying" framing I used. I also leaned on Director Malka's May/June buying at ~$80-83 as a demonstrated floor at today's price — I flagged the trailing 21-day silence myself in R1, but it's worth restating plainly: zero insiders have bought at this exact level this time, so the precedent is suggestive, not confirmed. Bull-valuation's reliance on a WallStreetZen analyst count (27 vs data pack's 30) and an unreconciled Zacks 2027 EPS figure are both flagged-but-unresolved in that file; I'd treat its 23.7x forward P/E as directional only, same as it says.

## Sources

- docs/analysis/hood-vs-bull/rounds/r1-bear-tape.md, r1-bear-product.md
- TDPro MCP, live pull 2026-11-06 post-close: get_gex_vex_ladder (HOOD, BULL), get_unusual_activity (HOOD, BULL), get_dark_pool (HOOD, BULL, 10d), get_put_call_ratios (HOOD), get_expected_move (HOOD)
- [CFTC Sues New York to Assert Prediction Market Oversight](https://news.bloomberglaw.com/esg/cftc-sues-new-york-to-assert-prediction-market-jurisdiction)
- [CFTC sues Minnesota, bringing prediction-markets preemption fight to six states](https://www.sheppard.com/insights/blogs/cftc-sues-minnesota-bringing-prediction-markets-preemption-fight-to-six-states)
- [Game Over for State Gambling Laws? The CFTC Pushes Prediction Markets Toward the Winner's Circle](https://www.pryorcashman.com/publications/game-over-for-state-gambling-laws-the-cftc-pushes-prediction-markets-toward-the-winners-circle)
- [Federal judge allows Ho-Chunk lawsuit against Kalshi sports markets to proceed (RICO dismissed)](https://tribalbusinessnews.com/sections/gaming/15617-federal-judge-allows-ho-chunk-lawsuit-against-kalshi-sports-markets-to-proceed)
- [Judge rules Ho-Chunk suit over online sports prediction markets can continue](https://insightonbusiness.com/judge-rules-ho-chunk-suit-over-online-sports-prediction-markets-can-continue/)
- [Robinhood Earnings: Subscription Growth Meets Rising Credit Stress (Panabee, AI-generated, flagged unreliable)](https://www.panabee.com/news/robinhood-markets-earnings-q3-2026-report)
- [Robinhood named in Anthropic's amended S-1 as a retail-selling broker](https://stocktwits.com/news-articles/markets/equity/robinhood-battles-rival-brokers-to-secure-retail-allocations-ahead-of-anthropic-ipo/cNGa9dDR9Pt) — confirms and firms up the catalyst flagged as unconfirmed in r1-bull-tape
