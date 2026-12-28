# Round 1 — Bear: Tape

## HOOD: the expensive name still priced for a story the tape is backing away from

HOOD is down 42% off its September high, RSI(14) 27.8, price under all four EMAs (8/21/55/89: 86.8/94.5/100.9/101.0 vs spot $80.91) [data pack]. That's a clean downtrend, not a dip. The dealer gamma flip sits at $84.88, above spot, and the ladder's primary strike is $80 with netGex -$5.17M and a STRONG, fully-negative vex alignment (-100) — dealers are short gamma into the support zone, which means hedging flows amplify moves rather than cushion them on a break (TDPro GEX/VEX ladder, 11/6 close; this describes positioning concentration, not a price target, per the rules).

Today's options tape contradicts the lagging put/call ratio. The ratio reads 0.51, "bullish," but the actual flagged prints for 11/6 show $12.94M in bearish premium vs $9.83M bullish, and five of the six largest single trades were sellers hitting the bid to close calls — de-risking, not buying dips (TDPro unusual activity, 18 flagged prints, 11/6). Ten-day dark pool flow is net distribution: 88 block prints, $99.8M sold off-exchange vs $60.0M bought, net -$39.8M (TDPro dark pool, trailing 10 calendar days). Insiders agree: 3 sells, 0 buys in 21 days, including a director who sold 92% of his position at $101 [data pack].

The valuation still assumes the growth story is intact. EV/adj EBITDA is ~21.6x on a quarter where net deposit growth ran "lighter than the 20% target, not linear" by the CFO's own words, crypto transaction revenue fell 55%, and cash sweep balances fell 9% [data pack, HOOD Q3 release/call]. The offsetting growth line, event contracts, is +6x YoY to $173M and now a real slice of transaction revenue — sitting on live legal exposure: Wisconsin's suit (filed April 2026, seeking an injunction against Robinhood's sports event contracts under its gambling statute) and the Ho-Chunk Nation's RICO suit are both active, and the CFTC itself is now suing three other states over the same jurisdictional fight, which tells you the preemption question is unsettled enough to make it to a courtroom, not resolved [theblock.co; Robinhood's CFTC-preemption defense via Axios/pymnts reporting]. A single-digit-revenue line carrying that much regulatory overhang is a thin reed for a stock still priced like Robinhood is the obvious long.

## BULL: a crashed, abandoned stock with an unresolved national-security cloud

BULL is down 53% off its high, has fallen 15 straight weekly closes from $9.74 (Sep) to $4.92, RSI 26.9, below every EMA [data pack]. Zero dark pool block prints in the last 10 days and zero flagged unusual options activity today (TDPro, both queries empty) — there's no institutional footprint left defending this name; it trades on retail flow alone. The GEX ladder only populates 3 of 13 strikes, with gamma flip at $4.69 barely under spot and the $5 strike carrying -$231K netGex at full negative vex — thin, binary positioning in a stock that can gap on no size.

The catalysts are stacked, not historical: the House China-ties report (-19% on 10/7) is unresolved, a securities class action has a 12/7/26 lead-plaintiff deadline that will surface more specifics, and FINRA just fined the firm $4.2M for AML and best-execution failures on 11/5 — the third AML/compliance action in three years after a 2023 $3M options-approval fine and a 2024 SEC AML settlement [data pack; natlawreview.com]. President Denier has sold 53,846 shares every two weeks straight through the crash (10/21 at $6.09, 11/4 at $5.39), which reads like an auto-sale plan that never paused to defend the stock. Analyst targets ($9-12, mean $11.25) predate or straddle the China report and haven't been cut to match — that's stale coverage, not a floor.

## Which is more dangerous to own

HOOD. BULL is already broken and cheap enough that most of the bad news is arguably in the tape. HOOD is the crowded long still carrying a growth multiple while its own fastest-growing revenue line sits on unresolved legal risk, core growth metrics are missing management's own targets, and today's real options flow and ten-day dark pool flow both show distribution under a put/call ratio that reads bullish. More capital is parked in the "it's fine, it's Robinhood" story than in BULL, and that's exactly the setup that gets hurt most when a crowded narrative stalls.

## Three claims I expect the bull desk to attack

1. That HOOD's 21.6x adj-EBITDA multiple is overpriced for growth that's already decelerating (net deposits, crypto, cash sweep) while an unresolved legal fight sits on the one line still compounding.
2. That today's options and 10-day dark-pool flow on HOOD show real distribution, not routine profit-taking after a volatile week.
3. That BULL's total absence of dark-pool and unusual-flow activity is a liquidity red flag rather than just normal small-cap quiet.

## Sources

- Data pack: `docs/analysis/hood-vs-bull/data-pack.md`
- TDPro MCP: get_dark_pool (HOOD/BULL, 10d), get_unusual_activity (HOOD/BULL, 11/6), get_gex_vex_ladder (HOOD/BULL), get_expected_move (HOOD/BULL), get_put_call_ratios (HOOD/BULL) — pulled 2026-11-06 post-close
- Wisconsin suit: https://www.theblock.co/news/regulation/2026-04-24-wisconsin-sues-kalshi-polymarket-robinhood-crypto-com-and-coinbase-over-sports-event-contracts-398765
- CFTC vs states / Robinhood prediction markets posture: https://www.axios.com/2026/09/08/robinhood-crypto-og-kalshi-prediction-markets and https://www.pymnts.com/markets/2026/robinhood-blocks-some-prediction-markets-over-insider-trading-worries/
- Webull FINRA fine: https://natlawreview.com/press-releases/finra-fines-webull-42-million-anti-money-laundering-and-best-execution
- Prior Webull compliance actions: https://rexsecuritieslaw.com/webull-financial-llc-investigation/ (2023 FINRA $3M); SEC Nov 2024 AML settlement reporting via https://www.investmentnews.com/fintech/trading-app-fined-3m-for-letting-youngsters-trade-options-spreads/234928 (related firm, same AML sweep)
