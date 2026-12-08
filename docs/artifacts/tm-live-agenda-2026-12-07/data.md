# TraderMatrix Live Agenda, Monday December 7 2026

Run of show. 40 minutes. Last live was Thursday morning, Dec 3.

Every price is the Dec 7 2026 regular session close unless labelled post-market.

## 1. Cold open: what changed since Thursday (3 min)

The tape first, because that is the story.

- Thursday Dec 3, the last live: INTC closed 63.06, RKLB 60.13.
- Friday Dec 4: soft jobs report, then NVDA fell 7.8% on the 10-Q delay story. RKLB gave back 7.0% to 55.93.
- Monday Dec 7: S&P 500 7,222.54 (-1.02%), Nasdaq 23,826.04 (-1.49%), Dow 50,420.61 (-0.67%), Russell 2,725.26 (-1.72%).
- Second straight 1% down day for the S&P.

Say it: The market is not selling stocks this week, it is selling two tickers, and the index does what they do. NVDA and TSLA are the whole screen.

## 2. NVDA and the only date that matters (8 min)

One timestamp now sits over the whole tape.

- NVDA closed 130.26, down 6.16%, after -7.8% on Friday. Roughly -13% in two sessions.
- It told the SEC on Friday it cannot file its 10-Q on time: material weaknesses in internal controls, senior management failed to set an appropriate tone, relationships not disclosed under the code of conduct.
- PwC's opinion on internal controls can no longer be relied upon. No restatement of past results.
- Filing lands inside the extension, due Wednesday Dec 9.
- Counterweight Monday: VP Vance said Huang is not under investigation.
- Wednesday Dec 9, 2pm ET: FOMC decision, 25bp hike to 4.00 to 4.25 roughly 95% priced, Warsh presser 2:30. CPI follows Thursday Dec 10.

Say it: A delayed 10-Q and a rate decision on the same afternoon is two-sided gap risk with a known timestamp. That is rare and it is sizeable before Wednesday, not during it.

## 3. Desk review: grade Thursday's setups (10 min)

Be honest on all four. Where it worked, where it died.

- RKLB: resistance 60/61, sell a call at 60, wait for 62 on volume. Thursday 60.13 (high 61.44), Monday 54.49. Right at the top.
- INTC: went long, trend line held, out at 58.7, want 62. Thursday 63.06 (high 63.92), Monday 55.64. Stop hit Friday.
- HL: like the 12 and 12.50 puts. Thursday not recorded, Monday 13.17 (+1.29%). Still alive.
- NBIS: published Dec 4: sell the 90 put at 101.65. Thursday 101.65, Monday 93.71 (-7.8%). 3.71 cushion left.

- RKLB tagged 61.44 Thursday, the exact shelf called on air, then gave back 9% in two sessions. After the bell Monday, DOT and FAA announced two rule changes to streamline commercial spaceflight, aiming at 10,000 licensed launches a year by 2035. Neutron's landing barge also progressed. The catalyst arrived from below 55 instead of above 62.
- INTC close the loop honestly: he went long Thursday off the trend line, it ran to 63.92, then the 58.7 out he named on air was hit Friday (low 57.68) and it closed 55.64 Monday. The trade worked, then gave it back at the stop. Not a broken setup, a real exit.
- NBIS: the put sold Dec 4 was 11.65 out of the money at a 101.65 close. Monday it closed 93.71, so the cushion is 3.71, and the intraday low was 92.79, which is 2.79 from the strike. Same contract, a third of the cushion, in one session, on his own convertible plus CoreWeave pricing a 3B share and warrant sale the same day.
- HL held while gold held 3,750 to 3,770.

## 4. Metals versus crypto (5 min)

Two very different kinds of pain.

- Spot gold near 3,770, -0.7% on the day. Silver near 46. Gold is still roughly one third below the January record of 5,589.
- The dollar is pressing a 21 month high, which is the whole metals story.
- Bitcoin crashed under 41,000 over the weekend, its lowest in nearly three years, on quantum and encryption fear. Back to 46,923 Monday.
- MSTR closed 64.21.
- He said Thursday he was buying MSTR again, plus BMNR and GLXY as the BTC, ETH and SOL positions. That trade got a weekend of pain and a Monday bounce.

Say it: What a crash through 41k does to the premium seller's math versus the accumulator's math. Same asset, opposite lesson.

## 5. What shipped since Thursday (8 min, screen share)

The product moved while the tape was ugly.

- Market Health page at tradermatrix.pro/market-health: volatility desk added (premium over realized, vol cone, VIX jumps, drawdown, cross-asset vol z), plus sector risk regime, liquidity stress, and sector money flow tabs. Cut back Sunday and the page now defaults to the plain view with the expert desk behind Advanced.
- Portfolio Lab: frontier, candidates, and risk decomposition on member holdings, with a panel on the positions page.
- GEX read card now shows max pain and put/call open interest.
- tm-mobile 1.0.12 shipped guest mode Thursday, 1.0.13 landed Sunday. Live on the App Store, with a submissions channel for feedback.
- Discord topics endpoint now key gated, feeding the topics sheet and card.
- Assignment expiry detection fixed to catch formerly linked accounts.

Say it: He asked for feedback on Market Health Sunday. Open the page live and read the chat instead of describing it.

## 5b. Code to show off (6 min, screen share)

The engineering is the product story. Pull up the code, not a slide.

- Portfolio Lab: the frontier, the candidate list and the risk decomposition are computed from member holdings on a route of their own. Show the math screen and what it actually returns when one holding is 40% of the book.
- ETF holdings tracker: issuer roll flags and streak day counting. Unglamorous, and the reason the numbers now tell the truth across a roll.
- Assignment expiry detection was missing formerly linked accounts. Fixed, and the query moved server side where it belongs.
- Discord topics endpoint is key gated and feeds the topics sheet and the card from one source.
- Super DD evidence pack: 79 SEC filings, Form 4s parsed out of the XML, every option strike that matters, and it prints two disagreeing gamma models side by side instead of averaging them into one comfortable number.
- The best demo of the night: comparing the TraderMatrix long-term note against the Super DD pack on NBIS found the note's five-year table running growth and margin math straight through a corporate separation. That is a real bug, found by pointing two systems at the same stock, and it is published.

Say it: Show the delete rule: the note drops any sentence carrying a figure it cannot tie to its evidence pack, and reports how many it removed. That is the whole trust argument in one line of output.

## 6. The four bugs promised on air (4 min)

Say what is true, not what sounds good.

- The X on the branding page snaps back to the top instead of staying put.
- Channel colors will not save for connected accounts.
- Right-click menu items missing in the chart.
- Watchlist showing 0%, seen five minutes before the open.
- Wanted: an option to show his position on the chart for connected accounts.
- Also verify the December 18 5 dollar call actually went in right, since it was a first option order placed that way.

Say it: If any are fixed on the current build, demo them. If not, say not yet out loud. This is the segment that builds trust.

## 7. Community and close (5 min)

- The How To Make Money With Trader Matrix series ran Saturday and is recorded. Recap it in one line and point people at it.
- VIP chat has been the busiest room all week, 379 messages since Thursday, more than general. Pull one live question.
- Close on the ask: feedback on Market Health, and app feedback into the submissions channel.

## Sources

1. Index closes: AP, RYZM and portfolio-terminal, all reporting the Dec 7 4pm ET close.
2. NVDA 10-Q: Reuters and StockAnalysis on the Dec 4 filing, with the extension ending Dec 9. Vance comment via ABC7, Dec 7.
3. TSLA and SpaceX: AP and TechCrunch on the Tesla 8-K terminating merger discussions, Dec 7.
4. FOMC: Federal Reserve calendar, meeting Dec 8 to 9. Pricing via CME FedWatch as reported by MNI and Admiral Markets. CPI Dec 10.
5. Metals and crypto: TradingEconomics, Kitco metals table, PriceGroup metals report.
6. RKLB and INTC closes: Rocket Lab investor relations historical lookup, MarketWatch, Perplexity Finance daily data.
7. NBIS: Perplexity Finance daily data, Longbridge, 247wallst.
8. Section 5 and 6: the TraderMatrix changelog for Dec 4 to Dec 6 and the Dec 3 show notes.
