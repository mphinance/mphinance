# The secret sauce, tested

A viral prompt for finding "real trading bots" was run against the live APIs on 20 Dec 2026. It is half right, and the half that is wrong is the half people would act on.

## The claim

"I'm going to get in trouble for giving you guys the secret sauce to find real bots. Well the posts with a little fake video of their agents is not it. You want to find real bots using strategies with a paper trail?" — TRON (@Tronthetrader), 20 Dec 2026.
https://x.com/Tronthetrader/status/2134465188673830980

It was a quote tweet of @coldfloatrp's post about a Grok bot that "went from 3x to 10x" because Elon said Grok 4.8 ships next week.
https://x.com/coldfloatrp/status/2134379018778489340

## What the prompt assumes vs what the API answered

1. "Filter for active small-size wallets" — no endpoint on either venue filters by size. Polymarket's trade firehose runs about 14 trades a second; Hyperliquid's wallet leaderboard is a single 39.9 MB static file.
2. "Verify PnL directly from the public API" — the leaderboards and the wallets' own PnL series disagree. Polymarket's monthly number-one wallet showed +$4.74M for the month on the board and -$43,040 in its own series.
3. "Inspect the actual recent fills" — userFills caps at 2,000. On a fast wallet that is under 20 hours of history; all three sampled wallets hit the cap.
4. "Open exposure" — Hyperliquid's default clearinghouseState omits builder (HIP-3) dexes. One wallet read $0 and actually held $3,386.
5. "Any real sub-$1 arbitrage" — none found. Buying full outcome sets in three live events cost 3.1% to 6.7% more than they pay.
6. "Any US access restrictions" — both venues exclude the United States in their terms and both ban VPNs.

## The wallet screen, run honestly

Hyperliquid leaderboard snapshot: 48,383 rows.
- 12,942 with equity between $3k and $250k
- 2,398 positive on day, week and all-time
- 773 with monthly turnover between 15x and 400x
- 459 inside a sane ROI band
- 408 after requiring all-time PnL at or under 6x equity

23 of the 408 were profiled by hand (portfolio, clearinghouseState on every dex, 2,000 fills each). Six were already losing money in the fills behind their positive month, including one at -$34,843.
https://stats-data.hyperliquid.xyz/Mainnet/leaderboard

## The three that survived

Ranked on Hyperliquid only. Monthly return on a $1,000 stake, from turnover x days x edge; in-sample ceilings, because the wallets were selected for winning.

- 0x67abe8a79fd6f6f4268d530694c6909dbfe8fdc1 — small-clip maker, mostly a levered BTC view. 61.4% maker, median fill $343, edge 62.9 bps, +18.0%/month. Grade MEDIUM.
- 0x5eeb5a0cb514bf3843d5f1c24752ee0e3b08f46c — taker-only directional, mostly UNI. 0% maker, median fill $400, edge 121.7 bps, +16.3%/month. Grade MEDIUM.
- 0x19b1e36f874f7c5a3c99cbcc4ac865d4249bf73f — high-turnover scalper across 59 markets. 1.2% maker, median fill $399, edge 26.8 bps against 3.1 bps of fees, +32.2%/month, 34 days of sample. Grade LOW.

Polymarket's candidates were worse: all three earned essentially all their profit in the last 30 days, and the wallet with 697 days of history was negative over the 667 days before that.
https://data-api.polymarket.com/v2/trades

## What the live data ruled out

- 0xad5353af — monthly leaderboard #1 at +$4.74M; its own series says -$43,040 for the month. 1.6M trades, $15 median clip, $177,189 of reward income against $98,431 all-time trading profit.
- Ranks 14 through 50 — 37 wallets with near-identical PnL and display names ending in the same millisecond timestamps.
- 0x349606c1 — +$1.40M month, -$2,461,932 all-time, max drawdown -$4.38M.
- 0x492442ea — +$1.54M month, -$2,039,104 all-time, max drawdown -$13.2M.
- 0x6ac5bb06 — +$129,961 all-time on $169.9M of volume; $696k of rebates.
- 0x58b3380f — -$48,952 all-time on $29.8M of volume.
- 0x204f72f3 (swisstony) — +$18.48M all-time but zero trades in 30 days.
- Sub-$1 multi-outcome arbitrage — none at tradeable size.

## US access

Hyperliquid Terms of Use, section 1.6: "The Interface is not available to 'Restricted Persons.' ... Restricted Persons include: (a) persons or entities who reside in, are located in, are incorporated in, or have a registered office in the United States of America or Ontario, Canada". Section 3.1.5 bans VPNs and proxy use.
https://app.hyperliquid.xyz/terms

Polymarket Terms of Service, effective 11 Aug 2026: "USE OF THE SITE, PLATFORM OR TECHNOLOGY FEATURES FOR TRADING IS NOT PERMITTED BY PERSONS OR ENTITIES WHO RESIDE IN, ARE LOCATED IN ... THE UNITED STATES OF AMERICA ...", with a separate clause forbidding VPN circumvention. Its geoblock endpoint answers blocked:true, country US, region WI from this connection.
https://polymarket.com/tos
https://docs.polymarket.com/api-reference/geoblock

## The same prompt, run twice

The prompt was also run exactly as written, no amendments, no prior findings, told to discover every endpoint itself: 112 calls, $1.27.

- Step 1 as written: a 1,000-trade snapshot covered 96 seconds and 460 wallets, of which 34 were on the month board. "Whale / HFT / market maker" has no thresholds, so the runner invented them.
- Step 2 as written: it found the leaderboard lie harder than we did. 0x976dcfd80d80e2e8359af7d01cc9250867af8b63 sits at +$1.2M for the month on the board and has +$811 all-time economic PnL in its own stats. About 28 wallets share an identical day PnL of 788.
- Step 5 as written: could not produce an expected return at all, because the API returns deposits: null, so a wallet's capital is unknown. Hyperliquid's US terms came back UNVERIFIED (the terms page 403s and the app is JavaScript); the directed run read the same terms out of the app's own bundle chunk, section 1.6.
- Both runs agree: no sub-$1 arbitrage. Lowest full set was 1.001.

## Method

Public, unauthenticated reads only. No wallet, no key, no order, nothing signed. Hyperliquid info API: https://api.hyperliquid.xyz/info. About 155 requests across two runs, paced at 0.6s or more, each with a read-only User-Agent. Analysis only.
