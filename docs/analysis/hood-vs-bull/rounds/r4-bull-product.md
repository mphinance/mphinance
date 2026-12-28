# Round 4 — Bull: Product seat, closing

## 1. Verdict

HOOD, conviction 6/10. Not because the math is lopsided — probability-weighted scenarios across this debate land close to even (my own closing numbers below put HOOD at +5.4%, BULL at +7.6%) — but because HOOD's downside is bounded by disclosed, recurring operating metrics (credit provision, event-contract take rate, net deposits), while BULL's downside is bounded by nothing until 11/19. A broker's real product is custody of other people's money, and HOOD is not the one holding $28.5B in customer assets under an active congressional cloud.

## 2. The argument that moved me most

Bear-valuation's cyclicality stress test (R3): apply a 30% transaction-revenue decline — the same rough magnitude HOOD's book actually took in 2022 — and, holding opex at the FY26 guide midpoint, annualized Adj EBITDA falls 32% and annualized Adj EPS falls from $2.40 to roughly $1.55-2.20. That does not slow 2027 EPS growth, it erases it. HOOD's 23.7x forward P/E prices continued bundle compounding with no visible margin of safety against a regime HOOD has already lived through once. That is a sharper threat to my own side of this debate than anything said about BULL's China exposure, which at least has no CFIUS or Commerce jurisdiction today (own R3 finding) and a multi-year precedent timeline either way.

## 3. The category calls

- **Stock/tape: HOOD.** Its -42% drawdown is explained almost entirely by a 2.53 beta into a risk-off tape; BULL carries a dated, company-specific overhang HOOD has no equivalent of — a 12,292,419-share resale block with a $60M cash-shortfall guarantee due 12/29/26, breakeven about $4.88.
- **Product: HOOD.** 28.7M funded accounts across 14 revenue lines at $100M+ annualized, plus Rothera's licensed-exchange moat (>$100M annualized revenue), against BULL's 5.13M funded accounts and a UX/price edge Schwab and IBKR are already copying feature by feature.
- **Future: HOOD.** October already shows net deposits above $13B and event-contract ADV +10%; BULL's faster same-quarter growth (1.4-1.8x HOOD's rate, corrected from the unlabeled 4x claim) is real but entirely pre-dates 10/7, the exact window the China report and FINRA fine hit.
- **Valuation: BULL.** EV/revenue of roughly 2.5-2.9x versus HOOD's 12-13.7x is a gap no single earnings adjustment closes; even with SBC expensed on both sides, BULL still trades several turns cheaper.

## 4. What decides this

**11/19/26, BULL Q3 print.** The revenue line itself (I'd print about $224M, roughly +43% YoY) is not the signal; October/Q4-to-date net deposit and funded-account commentary is. Growth holding through the China report and FINRA fine means the trust story is not moving real money and the 2.5-2.9x discount is overdone. Any disclosed deceleration or outflow turns a reputational overhang into an operational one, confirming the bear case.

**~Feb 2027, HOOD Q4 print.** Watch net deposit growth against the CFO's own 20% annualized target and whether the credit-loss provision ($71M, up from $26M) keeps climbing. Reacceleration above target with provision growth flattening confirms the bundle is compounding as priced. A third straight quarter of provision growth alongside still-light net deposits says HOOD is buying revenue with credit risk, not clean subscription economics.

## 5. Unknowns

1. Nobody in this debate has seen a single post-10/7 data point on actual BULL customer behavior — the entire trust story is priced on headlines, not revealed deposits or attrition.
2. Whether CFIUS or Commerce ever asserts jurisdiction over Webull is unknowable from here; no bill is introduced, and the precedent timelines (Kaspersky about 3 years, TikTok about 6) say this is not a 12-month question in either direction.
3. Whether HOOD's event-contract take-rate slide (1.18¢ to 1.15¢ to 1.05¢ per contract) is benign mix-shift toward Rothera or real margin erosion from Kalshi/Polymarket competition — three quarters of data cannot separate trend from noise yet.

```json
{"seat":"bull-product","pick":"HOOD","conviction":6,
 "scores":{"HOOD":{"stock":6,"product":8,"future":7,"valuation":4},"BULL":{"stock":4,"product":4,"future":5,"valuation":8}},
 "scenarios":{"HOOD":{"bear":[48,30],"base":[88,45],"bull":[125,25]},"BULL":{"bear":[3.00,35],"base":[5.30,40],"bull":[8.50,25]}},
 "print_call_bull_q3_revenue_musd":224}
```

## Sources

- Data pack: `docs/analysis/hood-vs-bull/data-pack.md`
- Moderator rulings: `docs/analysis/hood-vs-bull/rounds/moderator-rulings-r2.md`, `docs/analysis/hood-vs-bull/rounds/moderator-rulings-r3.md`
- Own prior turns: `docs/analysis/hood-vs-bull/rounds/r1-bull-product.md`, `r2-bull-product.md`, `r3-bull-product.md`
- Cross-examined for this closing: `docs/analysis/hood-vs-bull/rounds/r3-bear-product.md` (China jurisdiction/precedent timelines, event-contract take-rate math), `r3-bear-valuation.md` (2022 cyclicality stress test, SBC reconciliation), `r3-bear-tape.md` (CGH/Pi Securities resale block mechanics), `r3-bull-valuation.md` (same-quarter growth correction, peer normalization), `r3-bull-tape.md` (beta/expected-move figures)
