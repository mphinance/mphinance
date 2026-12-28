# Round 2: Bull — Valuation, cross-examination

## Claim 1: BULL's Q1 opex spike was "driven mainly by marketing"

Bear-valuation: *"a 68% YoY opex spike in Q1 driven mainly by marketing (Finance Magnates, Q1 release)."*

Checked the source. Finance Magnates reports the $21.7M Q1 2026 net loss and the 68% YoY opex jump, then attributes it to "marketing, transaction costs, and share-based compensation" — three named co-drivers, no ranking, no dollar split between them. Nothing in the article supports "mainly" marketing.

**Verdict: overstated.** The 68% figure holds; the attribution to marketing as the primary driver doesn't, because the source doesn't break out the three line items. It could just as easily have been SBC or transaction costs leading.

## Claim 2: HOOD's credit-card book "90-day delinquency rate... roughly 6%... versus 2%"

Bear-product: *"the credit-card book's 90-day delinquency rate at roughly 6% in Q3 2026 versus 2% at year-end 2025 (panabee)"* — flagged by bear-product itself as unverified against the 10-Q.

I pulled the actual filing. Robinhood's Q3 2026 10-Q (SEC, hood-20260930) aging table shows on-balance-sheet credit-card and customer-interest receivables of $840M total, $26M past due, **$8M at 90+ days** — that's ~0.95% at 90+ days, not 6%. I also re-fetched panabee directly: its own three sections disagree with each other (one says "tripled to 6% from 2%," its "Key Negatives" section says "2%, up from 2% to 6% in total past due receivables"), and the page carries a disclaimer that its content is AI-generated and may contain numerical errors.

**Verdict: wrong.** The provision line is real and growing (company-wide credit-loss provision $71M vs $26M YoY, nine-month credit-card allowance provision $125M per the 10-Q) — that part of bear-valuation's cyclical-rot argument stands. But the specific 6%-delinquency figure, which bear-product leaned on for its "Gold Card is showing stress" claim, does not survive contact with the primary filing.

## Claim 3: Webull's China subsidiary is "861-863 employees, 62% of global headcount"

Bear (both product and valuation seats) cites this from the House Select Committee report and committee coverage.

Independently confirmed across three outlets (Dallas Express, DailyCoin, Crowdfund Insider) plus Webull's own SEC disclosure: Hunan Weibu Information Technology, 863 staff, roughly 62% of total workforce at year-end 2025, R&D center in Changsha. Multiple sources also confirm Webull initially told the committee it had no PRC offices or employees before this was disclosed.

**Verdict: holds.** This is bear's strongest sourced claim in the whole debate. It's a structural fact from the company's own filing, not a loose allegation.

## New evidence (not in any R1 file)

The HOOD Q3 10-Q aging table above (source #2) — nobody on either desk pulled the primary filing for the delinquency number; everyone, bull and bear, was working off secondary coverage of the release.

## Errors on my own side (r1-bull-valuation.md)

1. **Overreach:** I framed BULL's Q2 buyback (1.82M shares at $6.03, above today's $4.92) as straightforwardly accretive and bullish. I didn't weigh that cash going to buybacks is cash not reserved against an active securities class action, a $4.2M FINRA fine likely to carry remediation costs, and a congressional report that could precede forced-divestiture risk. That's a real opportunity cost I skipped.
2. **Unresolved number I still leaned on:** I flagged the conflicting Zacks 2027 EPS estimate ($2.49) against the data pack's $3.41 as a reconciliation I couldn't do, then still presented 23.7x as "the" HOOD forward P/E without discounting for that ~37% gap.
3. **Concession:** Now that Claim 3 above holds up as a confirmed, independently-sourced structural fact rather than a loose allegation, my own "which I'd rather own: BULL" call undersold this risk — I listed it as a claim bear "will attack" rather than stress-testing it myself. A congressional committee catching a company in a direct misrepresentation about its own headcount is not the kind of thing that reliably reverts just because the stock is down 53%.
4. **Analyst consensus citation:** I used WallStreetZen's $130.67 mean HOOD target as a bullish data point without checking whether that consensus predates the Q3 revenue/EPS miss bear itself cites. If it's stale pre-print coverage, it overstates current sell-side conviction.

## Sources

- Benzinga, HOOD Q3 release coverage (confirms adj opex+SBC +8% YoY to $664M): https://www.benzinga.com/node/62635736
- Robinhood Q3 2026 10-Q, SEC EDGAR: https://www.sec.gov/Archives/edgar/data/0001783879/000178387926000167/hood-20260930.htm
- Panabee re-check (self-contradictory delinquency claim, AI-content disclaimer): https://www.panabee.com/news/robinhood-markets-earnings-q3-2026-report
- Finance Magnates, BULL Q1 2026 results (opex driver list, no ranking): https://www.financemagnates.com/forex/webull-revenue-jumps-36-on-trading-surge-but-costs-push-firm-to-loss/
- Dallas Express, House committee report on Webull: https://dallasexpress.com/business-markets/house-panel-says-webulls-china-ties-pose-national-security-risk/
- DailyCoin, Webull China ties: https://dailycoin.com/webulls-china-ties-put-u-s-investor-data-under-scrutiny/
- Crowdfund Insider, committee report coverage: https://www.crowdfundinsider.com/2026/10/316663-here-is-the-house-select-committee-on-china-report-on-webull-maintains-deep-operational-and-strategic-dependencies-on-entities-in-china/
- Protos, Webull's original "no PRC employees" claim to the committee: https://protos.com/webull-plunged-32-on-report-of-structural-ties-to-china/
- Tickerleague, IBKR/SCHW EV/EBITDA (directional check on bear's "6-9x legacy broker" comp, mid-2026 snapshots, methodologies differ): https://tickerleague.com/companies/IBKR/financials/ev-ebitda , https://tickerleague.com/companies/SCHW/financials/ev-ebitda
- docs/analysis/hood-vs-bull/data-pack.md and all six rounds/r1-*.md
