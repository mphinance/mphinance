# Decoding Halal Trader (halaltrader.substack.com)

## Profile
Halal Trader launched May 9, 2026. Author claims "18 years" in equity markets, runs Sharia-screened fundamental + technical analysis, with a companion Discord for paid subs. $200/mo or $1,000/yr (doubled from $100/mo around 7/13/26, grandfathering existing subs). Per Stock Market Watch: Substack finance leaderboard paid rank #132, 100+ paid subs, "Bestseller" badge.

Cadence: near-daily "Market Recap and Swing Setups" posts (sometimes 2x/day around volatile sessions), ToC always starts with "Macro" then (per older free posts) sector analysis / memory trade / swing setups. Free preview averages ~45-60 words of 550-800 total (~7-8% of the post) — just enough to deliver the "yesterday's call worked" hook and the ToC's first heading, then cuts. No table of contents is shown beyond heading #1; teaser style is 100% "we called it, join to see how."

## Evidence base
- `/tmp/sscan/halaltrader_preview.json` — the 5 target posts' free text.
- Full archive via `api/v1/archive?sort=new&limit=12&cursor=...` back to the May 10, 2026 first post (~80 posts total), including two fully-public (`audience: everyone`) posts and two Discord-onboarding posts that leak real past trades.
- Two full free posts pulled via `api/v1/posts/<slug>` (body_html included since `audience: everyone`): "Recap of An Incredibly Successful Trading Week" (7/11/26) and "How to Ride the Trend and Skip the Chop" / "Weekly Plan for July 20" (7/20/26) — these are the Rosetta Stone for the method and the recurring vocabulary ("memory trade," demand/supply zones, episodic pivots, risk-sized entries).
- Live price history (APP, SPY, MU) 8/11–11/11/26 via Trading MCP.
- WebSearch confirming AppLovin's Q3 earnings beat (reported AMC 11/4/26, revenue +55% to $2.18B, stock +23.5% after-hours off a year where it had been down ~60%, the S&P's worst performer).
- No public X/Twitter, StockTwits, or Notes presence was found for this author under "Halal Trader" — searches turned up only unrelated halal-investing content. Social teasing is NOT part of this pub's funnel; the funnel is entirely built from post to post ("read last week's post, join Discord").

## Per-post decode

### 1. Market Recap and Swing Setups for November 5, 2026
https://halaltrader.substack.com/p/market-recap-and-swing-setups-for-8a7 — Hidden: ~558 words (601 total, 43 free)

Free text: "The whole market ripped today, except the AI trade... are we out of the woods?"

- **CONFIRMED** "Today" = the Nov 4 session (post timestamped 11/5 00:35 UTC, i.e. that evening). SPY +1.65% (754.35→766.81), while MU fell -7.0% (855.10→795.23) the same day — that's the "except the AI trade" line, evidenced directly by the divergence between the index and the memory name they've centered the pub's "memory trade" thread on since June.
- **LIKELY** The hidden body argues this rip was FOMO/short-covering (explicitly stated as their framing one post later) and lays out the bull/bear macro scenarios plus "the strongest stocks I'd like to back going forward" — this exact phrasing and structure (macro scenarios → favored names) matches the free 7/20 post's template precisely.
- **GUESS** Specific swing names for the week are not recoverable; no later post named a fresh ticker from this date specifically (APP is credited starting the next post).

### 2. Market Recap and Swing Plays for November 6, 2026
https://halaltrader.substack.com/p/market-recap-and-swing-plays-fro — Hidden: ~545 words (608 total, 63 free)

Free text: "SPY hit both my downside targets in a single day... I'll cover macro, sector analysis, memory trade and swing setups below."

- **CONFIRMED** "Today" = the Nov 5 session (post timestamped 11/6 03:40 UTC). SPY opened 765.47, bottomed at 732.71, closed 733.00 — a -4.4% single-day drop, consistent with "hit both downside targets in a single day." Same session, MU collapsed from 795.23 to a 650 intraday low, closing 656.39 (-17.5%) — a far harder crash than the index, explaining why this is the one post that explicitly names a standalone "memory trade" section.
- **LIKELY** The hidden "memory trade" section argues whether MU's outsized drop is a buying opportunity or confirmation the memory cycle is rolling over — this exact debate ("is the memory trade over") is a recurring, named theme going back to an 8/1/26 post of the same title, where the author's consistent stance across 6 months has been bullish (MU/SNDK reloaded repeatedly on dips per the Discord-onboarding posts).
- **CONFIRMED (backward-looking)** The post also frames the prior day's rally (Nov 4) as "just FOMO and short covering" — matches post #1's divergence above.

### 3. Market Recap and Setups for November 9, 2026
https://halaltrader.substack.com/p/market-recap-and-setups-for-november — Hidden: ~734 words (792 total, 58 free)

Free text: "While the market bled last week, our top pick APP did pretty well with a 25-30% move... I focus on catalyst-based moves."

- **CONFIRMED** Ticker named: APP (AppLovin). AppLovin reported Q3 earnings AMC Wed 11/4/26 — revenue +55% to $2.18B, stock +23.5% after-hours off a brutal YTD (worst S&P 500 performer through that day). Price data: APP closed 271.75 on 11/4 (pre-print), gapped to open 349.83 on 11/5, and ran to a close of 356.10 (11/5), 391.22 (11/6), topping at 410.00 (11/9). A 25-30% move lines up almost exactly with an entry near the 11/4 close (271.75) and a trim in the 340-356 zone on the 11/5 gap (+25-31%) — i.e. they very likely called APP into the print or caught the gap open and started trimming same-day, consistent with the house style of "sold into strength" seen in the free 7/11 recap.
- **LIKELY** "Catalyst-based moves" is their explicit stated edge (also matches the 7/11 post: MU/GOOGL/DELL/META trades were all catalyst-timed — earnings, episodic pivots, demand-zone bounces). Expect the hidden body to credit the earnings call specifically and tout it as proof of the catalyst thesis.
- **GUESS** Exact entry/stop/share size not recoverable — real move (271.75→410, +51%) is bigger than the claimed 25-30%, meaning either they only caught part of the gap, or they're citing a specific tranche's print-to-print return, not the full week's high.

### 4. Market Recap and Setups for November 10, 2026
https://halaltrader.substack.com/p/market-recap-and-setups-for-november-3fc — Hidden: ~599 words (658 total, 59 free)

Free text: "We got the bounce as expected... market-wide move with almost every sector positive. 68% of stocks above their 5 EMA."

- **CONFIRMED** "Today" = the Nov 9 session (post timestamped 11/10 04:36 UTC). SPY +2.37% (735.29→752.69), MU +6.3% (690.00→733.15), APP +4.8% (391.22→410.00) — broad, sector-wide green day, matching "almost every sector positive."
- **LIKELY** Hidden body lays out "macro scenarios... and the strongest stocks I'd like to back going forward" per their template — i.e. a fresh swing watchlist built off the 68%-above-5EMA breadth thrust, probably including APP (riding the trend per their stated style of trimming into strength and re-adding) and the memory names (MU/SNDK-type) given the prior day's section.
- **GUESS** No specific new names recoverable.

### 5. Market Recap and Setups for November 11, 2026
https://halaltrader.substack.com/p/market-recap-and-setups-for-november-bfc — Hidden: ~529 words (558 total, 29 free)

Free text: "Choppy tape but today's price action stood out. And I have another high conviction swing after APP."

- **CONFIRMED** "Today" = the Nov 10 session (post timestamped 11/11 00:51 UTC). It was genuinely choppy/mixed at the index level: SPY -0.37% (752.69→749.92), APP -3.5% (410.00→395.51), while MU pulled back only -1.1% — a pause after two strong up days, consistent with "choppy."
- **GUESS** "Today's price action stood out" and "another high conviction swing after APP" name no ticker. The house pattern (APP was an earnings-catalyst call) plus the active "memory trade" thread makes a semiconductor/memory name, or another reporting-season catalyst name, the most likely category — but this is a template-based guess, not evidence. Could not confirm from any public source. This is the one post where the paywall is doing real, clean work: the hook ("I have another one") is dangled with zero decodable ticker.
- Nothing yet to check this pick against since it's only hours old relative to today (11/11).

## How the paywall sells
1. **Proof-of-call, every single post.** Every recap opens by crediting yesterday's/last week's call before teasing today's — APP's 25-30% in the 11/9 free text is a receipt, not analysis; it exists purely to make the still-paywalled new pick feel earned.
2. **ToC decapitation.** The free preview always shows the post's heading list truncated right after "Macro" — subscribers know sector analysis / memory trade / swing setups exist and are named, but see none of them. Structure is marketing; content is the product.
3. **Named, dangling sequels.** "I have another high conviction swing after APP" (11/11) is a cliffhanger with the antecedent (APP) proven and the new subject withheld — same device as "my next high conviction trade nobody [is talking about]" from 8/30/26.
4. **Discord as the real product, Substack as the brochure.** Two dedicated short paid posts exist solely to onboard new paid subs into Discord, and they casually leak real trade results (UMC +14%, BLZE +28%, MU +18%) to justify the price — these numbers don't appear anywhere in the recap posts themselves, so the funnel's best receipts are deliberately kept one layer deeper than even the paid newsletter.
5. **Religious/community framing substitutes for a track record page.** Alhamdulillah/mashaAllah markers and "the group" language build an in-group identity around the trades; there is no visible audited P&L, win rate, or disclosed track record anywhere in free content — trust is carried by tone and by the drip of partial, cherry-picked wins (APP, MU rounds, DELL rounds) rather than a full ledger.

## Decode score
Recovered maybe ~15-20% of the hidden value across the 5 posts: we nailed the macro "why" for 4 of 5 sessions and fully confirmed the APP earnings call with real price action, but the actual actionable content — the day's full swing-setup list with entries/stops/targets for each name, and the 11/11 "next high conviction" ticker — stayed behind the paywall in every single post.
