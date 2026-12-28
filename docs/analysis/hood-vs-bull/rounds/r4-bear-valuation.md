# Round 4: Bear — Valuation, closing

## Verdict

Neither is a buy at Friday's close, but if forced to own one for 12 months, it's BULL, weak conviction. Three rounds of scenario math put HOOD's probability-weighted fair value at $64.40, 20% below Friday's $80.91, while the same discipline puts BULL at $4.81, within 2% of its $4.92 print. That isn't a bull case for BULL. It's the valuation desk finding one name priced for compounding it hasn't shown in three quarters, and the other priced close to the trouble it already has.

## The argument that moved me most

Bull-valuation's peer-monetization table (R3): HOOD extracts 1.44% of platform assets annualized versus IBKR's 0.79% and Schwab's 0.22%. The legacy-broker de-rate I floated in R1 as HOOD's downside case assumes its asset base monetizes like theirs. It doesn't, by 1.8x and 6.5x. That doesn't make 23.7x forward cheap, but my bear case needs a reason the monetization rate itself compresses, not just a reason the multiple should converge to Schwab's. I didn't supply one across three rounds.

## The category calls

**Stock/tape:** HOOD wins. BULL carries a dated, real $60M CGH share-price guarantee that breaks below $4.88 (bear-tape R3) plus Form 144 sales landing roughly biweekly since January; HOOD has no comparable forced-selling overhang at these prices.

**Product:** HOOD wins. $173M of Q3 event-contract revenue (+6x YoY) and $396B of platform assets, 14x BULL's $28.5B, outweigh BULL's $3.99-versus-$5/month subscription edge.

**Future:** HOOD wins, narrowly. $396B of assets compounding +19% YoY dwarfs BULL's $28.5B regardless of how the China report resolves; BULL's 35-license APAC/LatAm footprint is a real but small moat against that base.

**Valuation:** BULL wins, decisively. 2.5x EV/annualized revenue versus HOOD's 12.2x (data pack) is a gap no single-quarter growth differential (BULL +51% Q2 vs HOOD +32% Q2, same-quarter per ruling #2) closes.

## What decides this

**11/19/26, BULL Q3 print and any October commentary on net deposits/funded accounts.** The first real read on whether the China report and FINRA fine cost Webull actual customer money or just its stock price. Confirmed attrition kills the cheap-for-a-reason-but-survivable case; accounts holding steady validates the valuation gap as overdone.

**~Feb 2027, HOOD Q4 print: net deposit growth versus the CFO's own 20% annualized target, and the credit-loss provision trend.** A third straight quarter of provision growth outrunning revenue growth confirms the margin book is buying growth with credit risk, not clean subscription economics. Stabilization there, with deposits back above target, is the bull case working as advertised.

## Unknowns

1. Whether the $60M CGH cash-shortfall obligation (due 12/29/26) gets paid, renegotiated, or waived.
2. Whether Congress actually introduces legislation closing the CFIUS/ICTS gap the House committee flagged on Webull; as of its own report, nothing is drafted.
3. HOOD's true consolidated credit-card delinquency rate: the $840M on-balance-sheet denominator is smaller than the $10.8B the Funding Trust purchased this year, and nobody in this debate reconciled the gap (ruling #3).

```json
{"seat":"bear-valuation","pick":"BULL","conviction":4,
 "scores":{"HOOD":{"stock":5,"product":7,"future":6,"valuation":3},"BULL":{"stock":4,"product":3,"future":4,"valuation":8}},
 "scenarios":{"HOOD":{"bear":[37,40],"base":[70,40],"bull":[108,20]},"BULL":{"bear":[2.74,45],"base":[5.23,35],"bull":[8.71,20]}},
 "print_call_bull_q3_revenue_musd":220}
```

## Sources

- docs/analysis/hood-vs-bull/data-pack.md
- docs/analysis/hood-vs-bull/rules.md, r3-brief.md, r4-brief.md
- docs/analysis/hood-vs-bull/rounds/moderator-rulings-r2.md, moderator-rulings-r3.md
- Own prior turns: rounds/r1-bear-valuation.md, r2-bear-valuation.md, r3-bear-valuation.md
- Cross-examined this round: rounds/r3-bull-valuation.md (peer-monetization table, EPS reconciliation), rounds/r3-bear-tape.md (CGH share block, Form 144 cadence), rounds/r3-bull-product.md, rounds/r3-bear-product.md (CFIUS/ICTS jurisdiction research), rounds/r3-bull-tape.md
- No new external lookups this round; all figures trace to sources already cited in r1-r3-bear-valuation.md
