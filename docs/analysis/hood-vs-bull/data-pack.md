# HOOD vs BULL: moderator data pack

As of close Friday 2026-11-06. HOOD = Robinhood Markets. BULL = Webull Corp (Nasdaq: BULL, Cayman foreign private issuer, files 6-K/20-F).

## READ THIS FIRST: data traps found while building the pack

1. **Period mismatch.** HOOD has reported Q3 2026. BULL has NOT. BULL reports Q3 on **2026-11-19**. Every BULL fundamental below is Q2 2026 or older. Any growth comparison is one quarter out of sync.
2. **Vendor EV on BULL is wrong.** Vendor shows EV $760M and EV/revenue 1.13x. That nets out cash that includes customer money. Corporate cash at 6/30 is $702M, segregated customer cash $1.22B is not the company's. Use the moderator EV below, or derive your own and show the math.
3. **Vendor share counts are single-class.** HOOD "793M" is Class A only (actual 901M A+B). BULL "455.8M" is stale (6/30 filing: 446.8M A + 83.9M B = 530.6M).
4. **AfterMath `get_ticker_intel` prices are stale** ($112.85 HOOD, $7.34 BULL). Do not use its dollar values. Holder counts only, and only as a retail-whale curiosity.
5. **`analyze_technicals` +DI/-DI look stale or broken** (shows +DI > -DI in a one-month crash). Do not cite DI, and do not cite "histogram contracting". RSI and EMAs reconcile with the bars.
6. **Customer assets for BULL:** $28.5B in the 6-K release. One aggregator said $24.0B. Use $28.5B.
7. **Gold subs:** release says 5.2M. CFO said "over 4 million" on a call transcript, likely a transcription or misstatement. Use 5.2M.
8. Stocktwits gives a score label and a legacy bullish_pct that contradict each other (HOOD: BEARISH score 32, bullish_pct 59.6). Quote the score only.

## Moderator-derived valuation (show your own math if you dispute it)

| | HOOD | BULL |
|---|---|---|
| Price 11/6 | $80.91 | $4.92 |
| Shares outstanding (A+B) | 901M | 530.6M (6/30) |
| Diluted weighted | 911M (Q3) | 542.6M (Q2) |
| Market cap (A+B basic) | $72.9B | $2.61B |
| Corporate cash | $5.83B | $0.70B |
| Debt | $2.66B long-term borrowings | ~$0.068B (revolver + notes) |
| Moderator EV | ~$69.7B | ~$1.98B |
| Annualized revenue (latest Q x4) | $5.70B | $0.795B |
| TTM revenue (vendor) | $5.08B | $0.672B |
| EV / annualized revenue | ~12.2x | ~2.5x |
| EV / TTM revenue | ~13.7x | ~2.9x |
| TTM GAAP P/E (vendor EPS) | 37.3x ($2.17) | 61.5x ($0.08) |
| Forward P/E (vendor) | 23.7x ($3.41) | 15.9x ($0.31) |
| Annualized adj EPS, latest Q | $2.40 → 33.7x | ~$0.32 → ~15.5x |
| EV / annualized adj EBITDA or adj op profit | ~21.6x (adj EBITDA $808M q) | ~7.9x (adj op profit $62.6M q) |
| Platform/customer assets | $396B | $28.5B |
| EV / customer assets | ~17.6% | ~6.9% |
| Funded accounts | 28.7M | 5.13M |
| EV / funded account | ~$2,430 | ~$386 |
| Assets per funded account | ~$13,800 | ~$5,560 |
| Annualized revenue per funded | $200 (reported ARPU) | ~$155 (derived) |

Caveats: part of each firm's corporate cash supports regulatory capital. BULL adj op profit and HOOD adj EBITDA are not the same measure. Both adjusted numbers exclude SBC.

## HOOD Q3 2026 (quarter to 9/30, reported 10/28 after close). Source: company release.

- Revenue $1,424M, +12% YoY. Slight miss vs ~$1.43-1.44B consensus. Adj EPS $0.60 vs ~$0.55-0.56 consensus. GAAP diluted EPS $0.51, -16%.
- Transaction $867M +19%: options $399M +31%, equities $121M +41%, **event contracts $173M +6x**, **crypto $120M -55%**.
- Net interest $415M -9% (lower sec lending, lower short rates). Other $142M +61% (Trump Account service revenue, Gold).
- Opex GAAP $739M +16%. Credit-loss provision **$71M vs $26M**. Adj EBITDA $808M, 57% margin (58% a year ago). GAAP net margin 33% vs 44%.
- Net income $476M -14%; includes $67M unrealized loss, mainly Robinhood Ventures Fund I (RVI).
- Funded 28.7M +7%. Gold 5.2M +34% (18% attach, ~40% of new). Platform assets $396B +19%. Net deposits $15.7B; TTM $71.0B. ARPU $200 +5%.
- Margin book $22.1B +59%. Cash sweep $32.3B -9%. Banking ~$5B deposits, 350K funded. Gold Card 1.3M customers, $19B+ annualized volume. Strategies $2B AUM. Retirement AUC $36.6B +51%.
- Volumes: equity notional $992B +53%; options 905M +48%; event contracts 16.4B +7x; crypto $50B -38%.
- Rothera (JV with Susquehanna) >$100M annualized revenue in first full quarter. 1% equity stake in Crypto.com and OG.com, up to 10% earnable. Robinhood Chain ~$50M gross fees (~$25M net per CFO), on-chain perps >$1B/day. Agents ~200K accounts, $1.6B notional.
- Buybacks: only $25M in Q3 at ~$105. Cumulative $1.3B at ~$48. Long-term borrowings went from $0 at 12/31/25 to $2.66B.
- October: net deposits >$13B incl $6B Dell family Trump Accounts gift. Volumes about 5% below Q3 high-water mark. Spreads a bit tighter. Early Q4 event contract ADV +10%.
- CFO on the call: net deposit growth lighter than 20% target, not linear (Wolfe's Chubak pressed this). Crypto take rate pressured by stablecoin product.
- FY26 adj opex + SBC guide $2.675-2.75B (top cut $25M).
- 14 revenue lines at $100M+ annualized. Dubai DFSA authorization (rollout 2027), MAS in-principle approval (Singapore). Canada via WonderFi. Mgmt says long-term >50% of business outside U.S.
- Named retail platform for the upcoming Anthropic IPO (Zacks via TradingView, 11/5). AMC CEO publicly refuses stock tokenization under new SEC rules (11/5). Wisconsin suing Robinhood and others over sports event contracts as illegal gambling.
- Next report ~Feb 2027 (one source says 2/9/27, unverified).

## BULL Q2 2026 (quarter to 6/30, reported 8/19). Source: SEC 6-K.

- Revenue $198.8M, +51% YoY. Order-flow rebates $113.0M. Handling charges $34.8M. Trading-related total $147.7M, +66%. Interest $42.8M. Other $8.3M. Contra $(12.4)M.
- Opex $153.4M +13%: brokerage $44.3M, tech $22.2M, **marketing $35.0M**, G&A $51.8M. SBC $17.1M.
- Pretax income $34.7M. Net income attributable $24.4M. Other expense, net $10.8M. H1 net income only $2.6M (Q1 was a $21.7M net loss).
- Adj op profit $62.6M, 31.5% margin. Adj net income $43.2M. GAAP diluted EPS $0.04.
- Registered 28.2M +13%. Funded 5.13M +8%. Int'l funded ~810K. Customer assets $28.5B +79%. Net deposits +7% YoY (no dollar figure disclosed).
- Equity notional $279B +73%. Options 213M +68%. DARTs 1.6M +62%. Vega AI ~480K active users.
- Corporate cash $702M. Segregated $1.22B. Customer receivables $1.01B (from $709M at 12/31). Equity $1.04B. Promissory notes $50M, revolver $17.6M.
- Buyback $100M authorized; bought 1.82M shares at $6.03 in Q2.
- 35 licences, operating in 18 markets. Pi Securities (Thailand) acquisition announced. APAC customer assets >$5B. Monark partnership for private-company SPVs. Prediction markets offered, no volumes disclosed. No formal guidance.

Prior-year comp for the coming print: Q3 2025 revenue ~$156.9M, customer assets $21.2B, funded 4.93M.

## BULL headline risks

- **10/7/26:** House China committee report calling Webull's China ties a national security risk. One summary says 62% of employees reside in China and alleges misrepresentation of China-based headcount. Webull disputes. Stock -19% to $5.89 that day.
- **Securities class action** covering purchasers 4/26/25 to 10/6/26. Lead plaintiff deadline 12/7/26.
- **FINRA fine $4.2M, AML and best execution** (11/5/26).
- President Denier selling 53,846 shares every two weeks (10/21 at $6.09, 11/4 at $5.39), holds ~2.06M. Reads like a plan; verify.
- Analyst coverage thin: 4 analysts, target range $9-$12 (these predate or may predate the fall). Rosenblatt cut to $12 from $15. Scotiabank "It's Time to Buy" (date unverified).

## Tape (11/6/26 close)

| | HOOD | BULL |
|---|---|---|
| 52w high / low | $139.75 / $63.52 | $10.37 / $4.50 |
| % off high | -42% | -53% |
| ~1yr (11/2/25 open) | -46% | -55% |
| Recent peak | ~$126.74 (Sep) | $10.19 (Sep) |
| EMA 8/21/55/89 | 86.8 / 94.5 / 100.9 / 101.0 | 5.27 / 5.79 / 6.66 / 6.94 |
| RSI(14) | 27.8 | 26.9 |
| ATR(14) | $5.67 (7.0% of price) | $0.35 (7.1%) |
| Beta (vendor) | 2.53 | 0.71 (short history, suspect) |
| Short interest (10/15) | 36.5M, 1.91 DTC, -8.8% | 37.2M, 2.08 DTC, -10.5% |
| % float short | 4.65% | 8.29% |
| Quality score (TMPro) | 57 Mixed | 41 Weak |
| IV rank (CBOE) | 41.6 | 30.1 |
| Gamma | negative; no computed flip | negative; flip $5.27, spot 7% below |
| Heavy strikes | 80, 85, 90 (70 and 75 big put OI) | 5.00, 5.50, 4.50 |
| Stocktwits score | 32 | 38 |
| Analyst consensus | Buy, 30 analysts, mean $130.67 | n/a, 4 analysts, mean $11.25 |
| Insiders, 21d | 3 sells, 0 buys (Dir sold 92% of holding at $101 w/ exercise; CAO to zero at $85; GC 2%) | 2 sells, 0 buys |

Pair: HOOD/BULL ratio ~16.4, 120-day z-score ~+1.08 on the prior close, 120-day correlation 0.81. They trade as one beta. HOOD fell week of 11/1 with bitcoin post-election. TMPro market-health composite 4.5/5 "HIGH" (4 alerts, 1 watch): the broad tape is stressed; SPY -4.4% per recent daily board note.

Weekly closes last 15 weeks:
- HOOD: 86.56, 93.29, 95.56, 108.13, 104.26, 122.11, 112.57, 119.82, 119.40, 112.74, 109.02, 98.87, 95.07, 84.99, 80.91
- BULL: 7.06, 7.32, 8.04, 8.78, 9.37, 9.74, 9.22, 8.25, 7.19, 7.34, 6.31, 6.07, 5.65, 5.17, 4.92

## Sources

- Robinhood Q3 release: https://www.stocktitan.net/news/HOOD/robinhood-reports-third-quarter-2026-4ko5a7g5094n.html
- Robinhood Q3 call transcript: https://www.investing.com/news/transcripts/earnings-call-transcript-robinhood-q3-2026-revenue-tops-14-billion-stock-falls-93CH-4977221
- Webull Q2 6-K: https://www.sec.gov/Archives/edgar/data/1866364/000121390026091702/ea030257601ex99-1.htm
- Webull Q2 investor deck: https://www.sec.gov/Archives/edgar/data/0001866364/000121390026091702/ea030257601ex99-2.htm
- House report coverage: https://www.benzinga.com/trading-ideas/movers/26/10/62215261/webull-stock-falls-after-house-panel-calls-its-china-ties-a-national-security-risk
- Oct 7 coverage: https://www.fool.com/coverage/stock-market-today/2026/10/07/stock-market-today-oct-7-webull-plunges-19-on-house-china-security-report/
- Class action: https://www.prnewswire.com/news-releases/bull-shareholder-alert-webull-corporation-securities-class-action-lawsuit---investors-with-losses-may-contact-suewallst-302930328.html
- FINRA fine: https://natlawreview.com/press-releases/finra-fines-webull-42-million-anti-money-laundering-and-best-execution
- Webull Q3 date: https://www.tradingview.com/news/prnewswire:99753dd5b5985:0-webull-to-release-third-quarter-2026-results-on-november-19-2026/
- Anthropic IPO note: https://www.tradingview.com/news/zacks:c93f75d47094b:0-anthropic-ipo-to-fuel-robinhood-s-retail-and-advisor-business-growth/
- AMC tokenization: https://www.tradingview.com/news/stocktwits:aac408eca094b:0-amc-won-t-consent-to-tokenized-stocks-under-new-sec-rules-ceo-says-tokens-let-brokers-fool-around-with-our-balance-sheet/
- Prediction market competition: https://blockworks.co/news/robinhoods-leap-shows-the-prediction-market-arms-race-is-underway and https://coin360.com/news/robinhood-prediction-markets-polymarket-volume
- TMPro MCP (GEX, IV, short interest, insider, snapshot), Trading MCP (fundamentals, technicals, pair), AfterMath (weekly bars), Stocktwits.
