# Round 3: Bear — Valuation, stress test and numbers

## What I now concede

My R1 order-flow-rebate math used the wrong denominator ($198.8M total revenue instead of $147.7M trading-related); I corrected that in R2 and won't repeat it. Per ruling #12, I'm dropping any implication that HOOD's $0 to $2.66B debt build "funds" the shrunk buyback; my R1 phrasing suggested timing-as-causation and no source supports that link. Bull-valuation's best point stands unbeaten: a $4.2M FINRA fine is 0.16% of BULL's market cap, and nothing in my own research below turns China/legal risk into a number that threatens solvency. I can't beat that with math, only with the unquantifiable tail: a congressional committee catching a company misstating its own headcount to Congress.

## Assignment: the numbers

**HOOD's convert.** Priced 6/22/26, closed 6/25/26: $2.2B total principal (full $2.0B base plus the $200M over-allotment), 0.00% coupon, matures 2029, initial conversion price $174.42 (5.7332 shares per $1,000). Capped calls cap dilution at $237.85 (~125% above the pricing reference), cost $123.2M. $290M of proceeds bought back 2.743M shares at ~$105.7. No dilution below $237.85/share, a 194% move from today's $80.91. (SEC 8-K: sec.gov/Archives/edgar/data/0001783879/000178387926000077). Conclusion: this isn't a near-term dilution threat at current prices, but it is $2.2B of debt serviced with zero coupon relief, due in full in 2029.

**SBC, the real gap.** HOOD's Q3 Adjusted EBITDA ($808M) adds back all $80M of quarterly SBC. But its separately defined Adjusted Net Income ($550M, Adj EPS $0.60) adds back only $2M of that $80M (CFO-transition related); the other $78M stays expensed, same as GAAP. GAAP EPS $0.51 vs Adj EPS $0.60 is mostly RVI marks ($67M) and intangible amortization ($9M), not SBC (stocktitan.net/news/HOOD/...). BULL does the opposite: its Adjusted Net Income ($43.2M vs GAAP $24.4M) adds back 100% of its $17.1M SBC, which is 91% of the entire GAAP-to-adjusted bridge (SEC 6-K ex99-1). So the "15.9x forward P/E vs HOOD's 23.7x" comparison compares a figure that's ~98% SBC-expensed (HOOD) against one that's 0% SBC-expensed (BULL). On a true SBC-adjusted basis both companies' TTM GAAP P/Es apply: 37.3x (HOOD) vs 61.5x (BULL, data pack). The "growth at a value multiple" thesis is an SBC-accounting artifact, not a real gap.

**HOOD cyclicality.** 2022: revenue $1.36B (-25% YoY from $1.82B), net loss $1.03B, GAAP EPS -$1.17; SBC that year was $654M, so even fully adding it back the loss was still ~$376M (investors.robinhood.com Q4'22 release). Today's transaction revenue, $867M of Q3's $1,424M (61%), is the same volume/sentiment-exposed category that cratered in 2022. My math on a 30% activity decline: apply it only to transaction revenue (conservative; net interest held flat) → annualized revenue falls from $5.696B to $4.656B (-18.3%). Hold Adj opex+SBC fixed at the FY26 guide midpoint ($2.71B) → Adj EBITDA falls dollar-for-dollar with the revenue hit, from $3.232B to $2.192B (-32.2%). After-tax at ~23.8%, annualized Adj EPS falls from $2.40 to ~$1.55 (-35.6%). Apply that same haircut to the Street's 2027 estimates ($3.41 vendor / $2.49 Zacks, conflict unresolved since R1): you get ~$2.20 or ~$1.60, both below 2026's $2.40 run rate. A 30% volume shock doesn't just slow 2027 growth, it erases it.

**BULL legal/China cost.** Disclosed fines: $4.2M (AML/best-ex, 11/5/26) + $1.6M (2025, social-media supervision) = $5.8M. Securities class-action settlements averaged a $17.3M median in 2025 (cornerstone.com); BULL is smaller-cap, so I'd bracket $5-25M. The best-execution independent-consultant cost is undisclosed; I found no comparable figure, so call it unconfirmed, roughly $1-5M by engagement scale. Total legal/remediation range: ~$12-35M, 1.7-5% of the $702M corporate cash. **China engineering relocation, my math:** Hunan Weibu is 863 staff, 62% of headcount (seat-confirmed, ruling #7). Fully onshoring to the US at ~$36-50K/head (China, inedjobs.com/Pebl, low-confidence) vs. ~$118-200K/head (US, same low-confidence source) implies $70-150K incremental cost/head, or $60-130M annualized against $88.8M current annualized tech spend and $250M annualized adj op profit — a 24-52% hit to op profit. A realistic alternative (relocate to India/Eastern Europe, not the US) cuts that to ~$10-20K/head, $8.6-17.3M, a 3-7% hit. Flag hard: these salary figures are thin sourcing, directional only.

**BULL's $702M cash.** Webull Financial LLC net capital $216.8M vs $26.6M required (excess $190.1M); Webull Securities US $0.83M vs $0.25M required. Combined broker-dealer net capital ~$217.6M (31% of $702M) sits inside regulated entities; of that, only $26.9M (3.8% of total) is the hard floor, but FINRA Rule 4110 withdrawal-notice and haircut rules mean the $190.1M "excess" isn't freely upstreamable on demand either (SEC 6-K ex99-2). That leaves roughly $484M (69%) genuinely free, outside the net-capital perimeter, for buybacks, fines, or legal defense.

## 12-month scenario table

| HOOD | Price | Prob | Math |
|---|---|---|---|
| Bear | $37 | 40% | 30%-activity-decline Adj EBITDA $2.192B annualized x 14x EV, +$5.83B cash, -$2.66B debt, /915M diluted |
| Base | $70 | 40% | Adj EBITDA ~$3.4B x 18x EV, +cash -debt, /915M |
| Bull | $108 | 20% | Adj EBITDA ~$4.0B x 24x EV, +cash -debt, /920M |

Weighted value: $64.40. vs $80.91 spot: **-20.4%**.

| BULL | Price | Prob | Math |
|---|---|---|---|
| Bear | $2.74 | 45% | Adj op profit $175M (legal+China drag) x 5x EV, +$702M cash -$68M debt, /550M diluted |
| Base | $5.23 | 35% | Adj op profit ~$280M x 8x EV, +cash -debt, /550M |
| Bull | $8.71 | 20% | Adj op profit $350M x 12x EV, +cash -debt, /555M |

Weighted value: $4.81. vs $4.92 spot: **-2.3%**.

## Print call

**BULL, 11/19:** ~$215-225M (+37-43% YoY vs Q3'25's $156.9M), below Q2's +51% pace on tougher comps and a cooler September. The metric that matters more than revenue: net deposit/customer-asset growth QoQ, the real-time test of whether the China headline is costing Webull actual accounts.

**HOOD, Feb 2027:** ~$1.40-1.45B, roughly flat QoQ, net interest still bleeding, crypto still depressed, event contracts/options offsetting. The metric that matters: net deposit growth rate vs. the CFO's own 20% annualized target, already flagged as "lighter than target, not linear."

## What kills my thesis

**HOOD:** Net deposit growth reaccelerates above 20% annualized for two straight quarters while the credit-loss provision growth rate flattens, confirming the margin book isn't translating into rising defaults.

**BULL:** A funded, dated plan to relocate Hunan Weibu's function out of China, paired with no further FINRA/committee action, would remove the one risk in this memo I can't price with a multiple.

## Sources

- docs/analysis/hood-vs-bull/data-pack.md, rounds/moderator-rulings-r2.md, all r1-*.md and r2-*.md
- HOOD convert closing 8-K: https://www.sec.gov/Archives/edgar/data/0001783879/000178387926000077/a991projectcatalyst-closin.htm
- HOOD convert pricing 8-K: https://www.sec.gov/Archives/edgar/data/0001783879/000178387926000074/projectcatalyst-pricingp.htm
- HOOD Q3'26 SBC/Adj EBITDA/Adj NI reconciliation: https://www.stocktitan.net/news/HOOD/robinhood-reports-third-quarter-2026-4ko5a7g5094n.html
- HOOD FY2022 results: https://investors.robinhood.com/news-releases/news-release-details/robinhood-reports-fourth-quarter-and-full-year-2022-results
- HOOD 2027 EPS estimates (conflicting, $3.41 vs $2.49): https://www.zacks.com/commentary/2948304/why-robinhoods-business-momentum-may-be-outrunning-earnings-estimates
- BULL Q2'26 Adj Op Profit/Adj NI reconciliation, diluted shares: https://www.sec.gov/Archives/edgar/data/1866364/000121390026091702/ea030257601ex99-1.htm
- BULL net capital table (6-K): https://www.sec.gov/Archives/edgar/data/0001866364/000121390026099290/ea030409301ex99-2.htm
- FINRA fine detail: https://natlawreview.com/press-releases/finra-fines-webull-42-million-anti-money-laundering-and-best-execution
- Cornerstone Research, 2025 median securities class-action settlement $17.3M: https://www.cornerstone.com/insights/press-releases/median-securities-settlement-amount-record-high/
- China vs US engineer pay (low confidence, flagged): https://www.inedjobs.com/2026/01/salary-comparison-usa-vs-china-2026.html , https://hellopebl.com/resources/blog/average-salary-in-china/
- Webull headcount estimates (disputed across sources, used only for the 863-at-Hunan-Weibu figure which is seat-confirmed per ruling #7): https://www.reveliolabs.com/companies/webull/employees
