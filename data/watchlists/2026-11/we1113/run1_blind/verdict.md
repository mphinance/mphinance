# Verdict, week ending 2026-11-13 (data to the 11-06 close)

Regime: risk-off (Market Health HIGH 4.5/5, VIX inverted, SPY -2.70% on the week, negative gamma about -$2.5B). The recap's own regime read was thin (1 of 14 screeners ran) and the options-flow label says risk-on lean, so I trusted Market Health and the breadth data. Plan is small: 3 names, 1.5R total, against about 4R last week.

## Kept
- META (6, 0.5R): best record, oversold, no known earnings in window. Close over 621, stop 604.5 (off the 600/605 round levels, below 607.5 support), targets 640 and 650. T1 clears the 632 200-day and the 625 dealer supply. Bull and bear both agreed it is a poor short.
- IWM (5, 0.5R): least extended, and the rotation away from megacaps helps it. Close over 276 (clears the 275 pin, which is partly Friday expiry), stop 271.3, targets 281 (above the 280.37 flip) and 285. Largest size is shared by three names; none gets more than half, and nothing is held as a "hedge".
- SPCX (5, 0.5R): best track record, ARK buying. Close over 135.5, stop 127.2 (under the 128 level), targets 143 and 148. Crowded, dark pool negative.

All three are breakout entries (last week's dip-only triggers missed both winners). No two are in the semis cluster. All are long shares or long calls only.

## Cut
AMD (bearish net flow, poor recent hits), MU, SMH, SNDK (falling knives or bounce-only, put-labelled "bullish" flow), MSTR (poor record, thin first target), GLW (no confirmation, wide spreads), RGA and URBN (illiquid options), MRNA (extended), RVTY/A/CRL (not tested this round, so no data to judge).

## Honesty notes
- Earnings dates beyond 11/13 were not available for META and SPCX; both expire 11/20 instead of 12/04 for that reason.
- MU, SNDK and META had a PUT as top trade under "bullish" net flow, so their bullish premium is unconfirmed.
- Scoring backtest: more agreeing sources did not beat SPY more often (4+ legs 45%), so convergence was not used as a reason.
- Several GEX levels (IWM 275, META 610/615) include Friday 11-06 expiry gamma that is gone Monday.
- Whoever holds the log of the run where .env_td_api was partly printed should rotate that key.
- Nothing was posted, sealed or ordered. No commits.

## Revisions after review (plan_1113.json)
Only META, IWM and SPCX changed. Triggers, sizes, scores and expiries are untouched. Reward to risk is measured from the trigger to the stop.
- SPCX: targets 143/148 -> 148/155. Stop kept at 127.2 (exactly 1.00 ATR of 8.30, so it cannot tighten). R is 8.30; T1 is now 1.51R, T2 2.35R. 148 sits in the 10/20-10/28 closing zone, 155 at the 10/22 high.
- META: stop 604.5 -> 596.5 (0.68 ATR -> 1.01 ATR of 24.14, under the 600 round level). Targets 640/650 -> 658/680. R is 24.50; T1 is 1.51R, T2 2.41R. 658 clears the 200-day (632), 21 EMA (649) and dealer supply (625); 680 is the 10/22 gap-down high. Caveat: the 11/05 low was 583.8, below the new stop, so a repeat of that range would stop it out.
- IWM: targets 281/285 -> 283.5/288. Stop kept at 271.3 (1.01 ATR). R is 4.70; T1 is 1.60R, T2 2.55R. The 279 200-day sits between trigger and T1.
- Re-clear: the why text on all three now says each trigger is a re-clear after a reversal (META 630 on 11/04 then 605; IWM 284.0 on 11/04 then 271.0; SPCX 141.3 on 11/03 and 135.9 on 11/04 then 123.6). SPCX also states it is 0.15 ATR under the trigger and can fire on a Monday gap or noise. All three triggers are still above the 11/06 close, so none has fired.
- Earnings: the platform feed (earnings.json and the calendar tool) only covers 11/02-11/06 and ignores date parameters, so it cannot answer for 11/09-11/20. From web search: Meta reported Q3 on 10/21/2026 (its own IR release) and its next date is a projection only (about 1/27/2027, unannounced). SPCX reported Q3 on 10/20/2026 per Earnings Whispers and Shacknews; no company release was found, and TipRanks still lists 11/05, so that is a conflict, not a confirmation. No print was found inside the hold for either, so flatBy stays null, but the dates are not confirmed from an official source for SPCX. Check Meta and SpaceX IR pages before sealing. The 11/20 expiry was left as is.
- Not changed: the "Honesty notes" line above saying earnings dates were unavailable is superseded by this section.

## Revisions round 2 (R-multiple basis changed to a realistic fill)
Basis: fill = trigger + 0.25 ATR (a close over the trigger, entered next session). Stops, triggers, sizes, expiries unchanged. Prior file saved as plan_1113.json.pre_fix.
- SPCX: T1 148 -> 153.5. Fill about 137.6, stop 127.2, risk 10.4, so 1.5R = 153.2. The issue note said "at least 152", but 137.6 + 1.5 x 10.4 is 153.2, so I used 153.5. T2 stays 155 (only 1.5 above T1; both sit around the 10/22 high of 154.3). The 0.15 ATR proximity to the trigger is stated in the why text and is a known Monday-gap risk, not removed. If the 0.5 ATR gap fill (about 139.65) happens, T1 is about 1.1R: sub-1.5R in that case.
- META: T1 658 -> 673 (fill about 627, risk 30.5, 1.5R = 45.75). T2 stays 680. The 11/05 low of 583.8 is under the 596.5 stop, so a repeat of that range stops it out; stated, not fixable without bending the stop.
- IWM: T1 283.5 -> 286 (fill about 277.2, risk 5.9, 1.5R = 8.85, so 286.05). T2 stays 288. T1 sits at the 11/04 high of 286.2. The 11/05 low of 270.23 is under the 271.30 stop, same caveat.
- Earnings: tried the Meta IR events page (investor.atmeta.com/investor-events): it lists no upcoming and no past events, so it neither confirms nor contradicts the 10/21 print or a late-January next date. SpaceX IR (investors.spacex.com) did not resolve (DNS failure). SPCX earnings stays UNCONFIRMED from an official source; flatBy stays null, and a human should check the SpaceX IR page before sealing. The 11/05 vs 10/20 conflict remains open.
