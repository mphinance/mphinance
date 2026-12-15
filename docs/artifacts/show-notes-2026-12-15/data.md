# Morning show notes, Dec 15 2026

## Run order

1. Open on the tape. SPY 697, sitting under the flip at 727, with both index chains reading negative.
2. The 08:30 PPI print. Consensus minus 0.2 percent headline and plus 0.2 percent core, and what it does to the open.
3. Levels. The SPY and QQQ chain from last night, and the plus or minus 1.7 percent expected move.
4. Movers. ORCL is the only optionable gapper over 4 percent, plus what the low-float stat is really saying.
5. Setups. CRWD, RKLB and COIN off the agreement screen, then the AAPL and KO breakdowns.
6. Flow. Monday's put sweep, with the caveat that strike and expiry are not in the feed.
7. Rotation. Defense and cyber in, financials and energy out.
8. What the desk collected. The overnight run of the nine collectors, and the four items that need a call.
9. Close. HEI after the bell tonight, Bowman at 10:00 once the show is done, JBL and LEN tomorrow.

## Clock (Eastern)

- 08:30: PPI, consensus minus 0.2 percent headline, plus 0.2 percent core
- 10:00: Fed's Bowman, after the show
- Tonight: HEI reports after the close
- Wednesday: JBL before the open, LEN after the close

## Levels (last night)

- SPY (negative): Last 697, Flip 727, Call wall 705, Put wall 700
- QQQ (negative): Last 632, Flip 657, Call wall 650, Put wall 635
- SPY expected move by tomorrow: plus or minus 1.7 percent, so the 68 percent band is 685 to 710.

## Movers

- ORCL +6.4%: 2.8 million shares, earnings, beat on the revenue guide. The only optionable gapper over 4 percent.
- Low float 30d: 37 percent of low-float gappers closed above the open, out of 180 names.

## Setups

- CRWD, Bull, 3 agree, 0 against, stop 192.00, target 230.00
- RKLB, Bull, 3 agree, 0 against, stop 51.60, target 65.00
- COIN, Bear, 3 agree, 0 against, stop 102.91, target 85.00
- AAPL, Breakdown, level 332.67, stop 343.14, target 322.20
- KO, Breakdown, level 93.43, stop 95.87, target 90.99
- Rotation: into defense and cyber, out of financials and energy.

## Flow (Monday totals, strike and expiry not in the feed)

- SPY puts $290M: Bearish sweep, Monday totals, strike and expiry not in the feed.
- QQQ puts $189M: Bearish, same caveat.

## Needs a call

1. Funnel account count collapsed. The rebuild wants to shrink the live account file from 315 accounts to 159, so the publish step refuses it. Either the rebuild is dropping accounts it used to keep, or the live file carries 156 ghosts. That is a number he quotes on air.
2. The funnel report never rewrites. The daily diff runs fine, but the readable report has been parked on the Oct 14 window since October. The content worth reading is buried in the log.
3. The overnight candle read needs a verdict. Two clean runs are logged now. The script records HTTP status only, no finding, so read the actual output before calling it closed.
4. The change-log watcher is dead. It has been timing out, and nothing noticed because it fails silently into its own log file.

## What the collectors returned

- Positioning snapshot | 17:05 Mon-Fri | last Dec 14 17:06 | ok. 1,200 rows written for 12-14. 42 days of history. Leaderboard total 16,518, down from 16,521 three weeks ago.
- Option-bar capture | 20:30 Mon-Fri | last Dec 14 20:40 | ok. Bars for the session captured, price paths rescored, six data files published.
- Live callout feed | every 5 minutes | last Dec 15 08:20 | idle. Self-limits outside market hours. Normal, nothing to fix.
- Sentiment collector | every 5 minutes | last Dec 15 08:20 | ok. 7,782 posts archived, 68 tickers in the last 24 hours, 2 new since the previous run.
- Telegram funnel watch | 09:15 ET daily | last Dec 14 13:39 | stale. The diff that ran is 12-13 to 12-14: 29,419 callouts, 36 shared-link clusters. The readable report on disk is still the Oct 14 window.
- 13F history sync | 23:40 Mon-Fri | last Dec 14 23:40 | ok. History through 2026-12-11, one day added. It runs a trading day behind the tape.
- Overnight candle read | 01:37 Tue-Sat | last Dec 15 01:37 ET | ok. HTTP 200, three sessions through 12-14. Second clean night in a row.
- Change-log watcher | every 5 minutes | last recent runs | broken. URL open timed out. Whatever it watches has not been read for a while, and it only fails into its own log.
- Stranded-work check | 09:10 daily | last Dec 14 09:10 | silent. Log is empty since it was installed. Either nothing is stranded, or it never writes.

## Still carried from last night

- [ ] Copy-as-prompt export beyond zero-DTE (dev). agreed on air, still unbuilt
- [ ] Wall view live on the projector (dev). he said by next week; that week is this one
- [ ] Focus-view list into the mobile app (dev). carried over, no owner yet
- [ ] Zero-DTE presets and more free-user access (product). he wants member feedback by the end of this week
- [ ] Sector-relative backtest (research). long strongest names in strongest sectors, short the weakest; flagged for Chad
- [ ] Gemini as an AI co-host, TraderMatrix over MCP (product). floated on air, not scheduled

Read off the box at 07:20 CT on Dec 15 2026: the schedule list, the collector logs and data, the 13F sync, the overnight read, and last night's recap. Prices and levels are deliberately absent. Pull them live. No order is staged by anything on this sheet.
