# Why We're Switching From TradingView to Vela

*Business 50% | Trading 30% | AI 20%*

<!--seo-title: Why TraderMatrix Switched From TradingView to Vela Charts-->
<!--seo-desc: TradingView added MCP quotas and sent a cease and desist. We moved our charts to LuxAlgo's open source Vela. The data, the timeline, and what we shipped.-->

**We pulled TradingView out of everything we build. The charts now run on Vela, the open source engine from LuxAlgo, and we're sending fixes back upstream.**

> **[ HOLE: your opener. The moment you decided. What broke, what pissed you off, the day you went "nope". ]**

## What TradingView did in two weeks

Here's the timeline, sourced, no adjectives.

- <span style="color: gold">**Nov 16 to 23:**</span> TradingView's pricing page grew an "AI" section. [MCP server requests are now capped per day by plan: 10 on Essential, 20 on Plus, 50 on Premium, 500 on Ultimate](https://pricingsaas.com/companies/tradingview.page2/diffs/2026W48). AI Copilot became a paid add-on on everything below Ultimate.
- <span style="color: gold">**Nov 30:**</span> the maintainer of `tvscreener`, a popular open source Python screener, [got a cease and desist from TradingView, Inc.](https://pypi.org/project/tvscreener/1.0.0/) The notice cited the Terms of Use and the use of the TradingView name. Every earlier version was pulled. Version 1.0.0 is just the notice.
- **Same week:** [the Pine Screener went quota based](https://pricingsaas.com/companies/tradingview/diffs/2026W49).
- <span style="color: gold">**Dec 7, when I checked:**</span> `tradingview-screener`, the other popular open source screener library, returns a 404 on both PyPI and GitHub.

> **[ HOLE: your take. Greed, platform risk, whatever you actually think. This is the "they're pissing everyone off" part. Fable's nudge: this is your casino vs gambler story. Building on scraped data makes you the guy at the table, and the house just changed the rules. You sell premium because you'd rather be the house. ]**

## What we ripped out

- **momentum-mcp**, my open source trading MCP server, used TradingView scanner data for breadth, market-top and screener scores. All of it is gone as of today.

> **[ HOLE: optional, tell this one as a story. What you typed, what came back 404, what you muttered. Who ran the six-decimal check (Claude did, if you want to name the copilot). ]**
 The replacement indicators are plain pandas, checked against the old library to six decimals. That check also caught two bugs we'd been living with: MACD's signal and histogram lines were swapped, and the ADX direction lines were read off the wrong columns.
- **TraderMatrix** never touched TradingView's data. Some older charts still run on TradingView's free Lightweight Charts library and stay for now, but every new chart is Vela.

## Why Vela

![TradingView vs Vela](compare.png)

- <span style="color: gold">**Apache 2.0.**</span> We can put it behind a paywall, ship it in an app, fork it. TradingView's free Advanced Charts license only covers public, non paywalled pages.
- **[1,681 stars and 343 forks](https://github.com/LuxAlgo/Vela)** on a repo that's been public since July.
- <span style="color: gold">**Five releases between Nov 11 and Dec 7**</span>, v0.10.6 to v0.11.2.
- Crypto data comes straight off Coinbase, Hyperliquid and Binance, exchange to browser, no middleman.
- LuxAlgo was founded in 2020 and [made its name as one of the biggest indicator publishers on TradingView itself](https://hauteliving.com/2022/05/lux-algos-uncanny-accuracy-makes-it-the-top-vendor-on-tradingview/713315/). Then they built their own engine and gave it away.

> **[ HOLE: why it actually feels better to use. Your hands-on take, the "it's been treating me well" part. ]**

## What we've shipped on it

**TraderMatrix**
- Nov 24: Vela lands as a chart engine for Apex levels.
- Then the full `/chart` workspace: saved drawings, intraday, our gamma and Apex levels drawn right on the chart, and Arya can read and edit the chart for you.
- Today: upgraded to v0.11.2, plus a daily job that opens an upgrade PR every time LuxAlgo ships, so their fixes reach members within days.
- Queued: free crypto charts at `/crypto`, on Coinbase and Hyperliquid data. No login.

**ThetaDaddies**
- Nov 28: the Vela `/chart` workspace went live.
- Up to four charts at once, pinch zoom on mobile, save the chart image to your Photos, and a one click 2x bull and bear ETF chip next to the ticker.

> **[ HOLE: ThetaDaddies context. Who they are to you, why they jumped on it too. A community named for selling premium; the word premium appears nowhere else in this post. ]**

**Upstream, back to Vela**
- [#494](https://github.com/LuxAlgo/Vela/pull/494): the `height` option was accepted but never sized the chart.
- [#515](https://github.com/LuxAlgo/Vela/pull/515): any resize closed the drawing editor, so opening the phone keyboard killed it.
- [#516](https://github.com/LuxAlgo/Vela/pull/516): the drawing toolbar didn't fit inside a narrow chart.

All three are phone bugs.

> **[ HOLE: optional tease. The React Native port. Say as much or as little as you want. ]**

## Where to find LuxAlgo and Vela

Go star the repo. If it breaks on your phone, file it. We did, three times.

- **X:** [@LuxAlgo](https://x.com/luxalgo) and [@velacharts](https://x.com/velacharts)
- **Founders on X:** Sean Mackey [@smackey](https://x.com/smackey) and [@alexgrover14](https://x.com/alexgrover14)

> **[ HOLE: confirm @alexgrover14 is co-founder Alex Pierrefeu before publishing. Both are linked from luxalgo.com's About page and "alexgrover" is the top committer on Vela, but I couldn't confirm it's the same person. ]**

- **YouTube:** [LuxAlgo](https://www.youtube.com/channel/UC-luaBAGSqZ---25Wifnnhg)
- **Discord:** [discord.com/invite/LUX](https://discord.com/invite/LUX)
- **LinkedIn:** [LuxAlgo](https://www.linkedin.com/company/luxalgo)
- **GitHub:** [github.com/LuxAlgo](https://github.com/luxalgo), and the engine itself at [LuxAlgo/Vela](https://github.com/LuxAlgo/Vela)
- **Site:** [luxalgo.com](https://www.luxalgo.com)
- **TradingView:** yes, they're still on it, [u/LuxAlgo](https://www.tradingview.com/u/LuxAlgo/).

> **[ HOLE: the jab here, if you want one. ]**

> **[ HOLE: your close. What's next for the charts, the jab or the wink you want to end on. ]**

~ Michael

[tradermatrix.pro](https://www.tradermatrix.pro/?ref=MPHINANCE)

---

*If this helped, subscribe so the next one lands in your inbox.*
