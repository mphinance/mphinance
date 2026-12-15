# Show follow-ups

Date: 2026-12-15. Read Tue Dec 15 2026, 07:20 CT.

Art is late, so this is the sheet he would have walked in with. Every line below was read off the box this morning. Nothing is recalled from memory.

## Decisions

1. Funnel account count collapsed. The rebuild wants to shrink the live account file from 315 accounts to 159, so the publish step refuses it. Either the rebuild is dropping accounts it used to keep, or the live file carries 156 ghosts. That is a number he quotes on air.

2. The funnel report never rewrites. The daily diff runs fine, but the readable report has been parked on the Oct 14 window since October. The content worth reading is buried in the log.

3. The overnight candle read needs a verdict. Two clean runs are logged now. The script records HTTP status only, no finding, so read the actual output before calling it closed.

4. The change-log watcher is dead. It has been timing out, and nothing noticed because it fails silently into its own log file.

## Collectors

- Positioning snapshot | 17:05 Mon-Fri | last Dec 14 17:06 | status ok. 1,200 rows written for 12-14. 42 days of history. Leaderboard total 16,518, down from 16,521 three weeks ago.
- Option-bar capture | 20:30 Mon-Fri | last Dec 14 20:40 | status ok. Bars for the session captured, price paths rescored, six data files published.
- Live callout feed | every 5 minutes | last Dec 15 08:20 | status idle. Self-limits outside market hours. Normal, nothing to fix.
- Sentiment collector | every 5 minutes | last Dec 15 08:20 | status ok. 7,782 posts archived, 68 tickers in the last 24 hours, 2 new since the previous run.
- Telegram funnel watch | 09:15 ET daily | last Dec 14 13:39 | status stale. The diff that ran is 12-13 to 12-14: 29,419 callouts, 36 shared-link clusters. The readable report on disk is still the Oct 14 window.
- 13F history sync | 23:40 Mon-Fri | last Dec 14 23:40 | status ok. History through 2026-12-11, one day added. It runs a trading day behind the tape.
- Overnight candle read | 01:37 Tue-Sat | last Dec 15 01:37 ET | status ok. HTTP 200, three sessions through 12-14. Second clean night in a row.
- Change-log watcher | every 5 minutes | last recent runs | status broken. URL open timed out. Whatever it watches has not been read for a while, and it only fails into its own log.
- Stranded-work check | 09:10 daily | last Dec 14 09:10 | status silent. Log is empty since it was installed. Either nothing is stranded, or it never writes.

## Carried over

- [ ] Copy-as-prompt export beyond zero-DTE (dev). agreed on air, still unbuilt
- [ ] Wall view live on the projector (dev). he said by next week; that week is this one
- [ ] Focus-view list into the mobile app (dev). carried over, no owner yet
- [ ] Zero-DTE presets and more free-user access (product). he wants member feedback by the end of this week
- [ ] Sector-relative backtest (research). long strongest names in strongest sectors, short the weakest; flagged for Chad
- [ ] Gemini as an AI co-host, TraderMatrix over MCP (product). floated on air, not scheduled

## Open loops

- Wednesday morning show: announced on air for Wed Dec 16, which is tomorrow
- Blunder picks: the blunder tag shipped, nobody has picked the first batch
- Duplicate YouTube broadcast: one survived the Dec 14 stream and had to be deleted by hand
- Nav memory: he could not find the leverage and 2x ETF page again

## Open at show time

- Index tape and VIX: pull at show time, do not read a stale quote into the stream
- Zero-DTE page: live demo of the extended-hours column and the presets
- Last night's clips: the 80/20 walk-through and the rebalance example are the two best segments

Read off the box at 07:20 CT on Dec 15 2026: the schedule list, the collector logs and data, the 13F sync, the overnight read, and last night's recap. Prices and levels are deliberately absent. Pull them live. No order is staged by anything on this sheet.
