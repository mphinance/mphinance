# Round 2: Bear — Valuation, cross-examination

## Claim 1 (bull-valuation): "BULL's top line is growing roughly 4x faster (+51% vs +12%)"

Quote, in full: "Forward P/E is 15.9x versus HOOD's 23.7x, while BULL's top line is growing roughly 4x faster (+51% vs +12%)." Neither growth rate is labeled with a period in that sentence. +51% is BULL's Q2 2026 YoY growth (quarter ended 6/30, reported 8/19). +12% is HOOD's Q3 2026 YoY growth (quarter ended 9/30, reported 10/28). BULL has not reported Q3 2026; it reports 11/19. This is exactly the trap the data pack flags first, in boldface: "Any growth comparison is one quarter out of sync." The bull desk's own valuation seat built its central "growth at a value multiple" thesis on an unlabeled cross-period comparison that rules.md explicitly requires to be labeled. **Verdict: overstated.** Directionally BULL is probably growing faster, but the stated comparison violates the debate's own evidence rule and gives false precision to a 4x claim nobody can currently verify same-quarter.

## Claim 2 (bull-valuation): "23 Buy/1 Strong Buy/3 Hold of 27 analysts, mean target $130.67 (WallStreetZen...)"

I re-pulled the cited WallStreetZen page today. It now shows **24 analysts** (not 27): 15 Strong Buy, 6 Buy, 3 Hold, 0 Sell, mean target **$132.29** (range $100-$170), against a reference price of $78.39. That doesn't match the quoted breakdown or target at all — the composition is inverted (bull-valuation implied only 1 Strong Buy; actually 15 of 24, 62.5%, are Strong Buy). **Verdict: wrong as cited**, though the error cuts in the bulls' favor, not against it — sell-side is more lopsidedly bullish than bull-valuation reported, not less. New evidence worth weighing on the other side of the ledger: a mean target of $132 that hasn't moved down despite HOOD's Q3 miss and the CFO's "lighter than target, not linear" admission is a sign of analyst anchoring, not independent validation. Stale, un-downgraded coverage is not a floor; it's exactly the kind of crowded, unexamined consensus my R1 argued the stock is still priced off.

## Claim 3 (bull-product, other seat): "Rothera... became a top-three U.S. designated contract market within its first full quarter of real scale ([Blockworks])"

I fetched the cited Blockworks article directly. It never mentions Rothera or any top-three DCM ranking. It discusses Robinhood/Susquehanna acquiring 90% of MIAXdx and building a prediction-market venue, plus unrelated stats (12B event contracts in 2025, Q4 "other transaction revenue" +300%). **Verdict: unverifiable, functionally wrong as cited** — the linked source does not support the specific claim attributed to it.

## Errors on my own side (bear desk)

1. My R1 wrote "57% of trading-related revenue is order-flow rebates ($113.0M of $198.8M)." $198.8M is BULL's *total* revenue, not the $147.7M trading-related subtotal in the data pack. $113.0M is 57% of total revenue but 76.5% of trading-related revenue. I used the wrong denominator for the label; the dependency point stands, the stated math didn't.
2. I wrote the $67M Q3 net-income hit "was" the RVI mark; the data pack says "mainly" RVI, implying other components I didn't account for. Minor overstatement of attribution.
3. I cited a Benzinga figure (combined adj opex+SBC up 8% YoY to $664M) to argue adj EBITDA understates real dilution cost. Re-checking that link today returned a 403; I can't re-verify it right now and flag it as unconfirmed.
4. I called HOOD's buyback pace "shrinking" off one quarter's $25M figure with no prior-quarter baseline in the data pack to compare against — an inference, not a sourced fact.
5. Cross-check against my own desk: bear-tape states "the dealer gamma flip sits at $84.88, above spot" for HOOD, but the moderator data pack lists HOOD gamma as "negative; no computed flip." Someone on the bear desk is working from a different data cut than the data pack; that $84.88 figure is unreconciled and shouldn't be treated as confirmed.

## Sources

- docs/analysis/hood-vs-bull/data-pack.md
- docs/analysis/hood-vs-bull/rounds/r1-bull-valuation.md, r1-bull-product.md, r1-bull-tape.md, r1-bear-valuation.md, r1-bear-product.md, r1-bear-tape.md
- WallStreetZen HOOD forecast, re-pulled 2026-11-06 (new evidence): https://www.wallstreetzen.com/stocks/us/nasdaq/hood/stock-forecast
- Citizens analyst Devin Ryan Robinhood Chain $365M/2027 projection, methodology detail (new evidence): https://cryptobriefing.com/robinhood-chain-365m-revenue-projection-2027/
- Blockworks 0xResearch issue cited by r1-bull-product, re-fetched and checked against the specific claim (new evidence): https://blockworks.com/newsletter/0xresearch/issue/post_53356fc0-1454-45b4-9301-423ad833f3ce
- Benzinga SBC/opex figure, re-check attempt (403, unconfirmed): https://www.benzinga.com/node/62635736
