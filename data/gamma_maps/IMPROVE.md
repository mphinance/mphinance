# Tomorrow's Map: nightly improvement backlog

The 21:00 cron (`37c6eec1`) ships ONE improvement per night from this list (or one it
found in that night's run), and moves it to Done with the date. Only changes to levels,
grading or how the record is reported get announced in the note's "What changed". Chart
labels, overflow, collisions and caption fixes are logged here and never announced. Add new ideas to the bottom of Candidates as they come up.

Rules: never lower MIN_GRADED, never change the grader to make the record look better,
never undo a SKILL.md rule. If a change touches grading, say so in the changelog
plainly. Small and correct beats big and clever. Skipping a night is fine if nothing
on the list is safe to ship in ~20 minutes; say so in the thread.

The changelog `text` is published under Michael's name; this file is the engineering
log. Keep them separate. Changelog: at most two sentences and 280 characters, what the
reader will see differently and why. No mechanism, no replay counts, no story of how the
bug was found, no "tonight" or "yesterday", and nothing stronger than the note's own
scoreline. The poster prints `changelog HELD` and skips any entry that breaks the length
or date rule: rewrite it so it goes out on the next note.

## Candidates
- **Flip-break claim (top priority, needs ~10 more long-gamma nights before it can ship).** Through 11-11, `record.byRegime` reads long-gamma ceilings 2/2, long-gamma floors 3/12, and all three long-gamma sessions that moved a typical day or more (10-14, 10-22, 11-05) went DOWN through the flip. The candidate rule: on a long-gamma book the ceiling is the claim, and "a close under the flip means no floor" is a second, scoreable claim (scored as: after a close under the flip, the session finishes >= 1 typical day below spot). This is a grading change, so it goes in the changelog when it ships, and it ships only if the split still holds on nights it did not shape. Do not ship it off these 25 sessions; they are where the idea came from.
- `record.bySize` (added 2026-11-12, reporting only) splits the record by `graded.moveX`, the session's close-to-spot move over the `expected` the map carried in. Through 11-11: 7 big days scored 0/8 (and $5 0/8), the other 17 scored 14/24 (and $5 13/25). Do NOT publish a "normal days only" rate: the map cannot tell a big day in advance, so filtering on the outcome is the selection problem in reverse. The useful follow-up is whether the night-before book (netGEX sign/size, now stored from 11-11) predicts a big day. If it does, the IF row can say "levels off tonight" before the session, which is a claim; if it does not, bySize stays a diagnostic.
- Report the non-round-level split (`record.nonRound`) in the thread every night, so we can see if gamma beats round numbers on non-round strikes before it is publishable.
- Road weighting: track which road price took vs. which the map leaned toward, once there are 10+ live sessions.
- The TraderMatrix port (`backend/src/services/share/tomorrowMap.ts`, other repo) now differs on the ELSE band. Sync it next time that repo is open.
- The DOWN road can now lead with the cushion or the put wall. Check the waypoint label does not collide with the road line when the trigger is also the first drawn dot.
- `brake` is only computed when `gate` exists, so a book with a long-gamma strike above spot but none heavy enough to be a ceiling yields no brake at all. Worth checking whether that is intended or an artifact of the gate-first ordering.
- Two of the last three sessions graded RANGE and the third was a trend day that missed both levels. Once there are 10 live sessions, check whether misses cluster on trend days, and whether `expected` (the typical-move yardstick) is too small after a gap.

- Three of the last four graded sessions had levels marked UNTESTED (2, 1, 2). If the levels the map names sit outside a typical day most nights, the band around spot may be too wide for the book being drawn.

- The UNTESTED rate is the thing to watch next: the 10-16 session graded 0/0 tested, meaning every level the map named was out of reach for the whole day. Count how often that happens; if it is common, the band around spot is drawing levels no session visits.
- `triggerNote` fired on its first night. Track how often it fires: if it is most nights, the trigger-selection chain is picking levels too close to spot and the real fix is upstream of the caption.

- `brake` was undefined again tonight (3 of the last 5 maps). The gate-first ordering candidate above is no longer hypothetical; check whether the UP road is routinely missing its middle waypoint.

- `lastCall.total` was 0 on two of the last six sessions (every named level out of reach). Now that the note says so out loud, watch whether readers see "nothing to score" often enough that the band is the real problem.
- Now that the rate publishes with a chance-of-noise number, track how many graded levels it takes for the gap to clear it. At 1.5 levels per session, 10 sessions bought 15 levels; the honest horizon for a real claim is probably 40+.
- Two of the last three sessions graded WHIPSAW. If the map's own triggers are both getting hit on the same day most weeks, the IF/IF/ELSE framing is describing a day that does not exist, and the roads may be too close to spot.

- Tonight's trapdoor at 762 sits 1.96 under a 763.96 close, under a third of a typical day, while the up trigger sits 3.04 away. `triggerNote` did not fire. Check the near-trigger threshold against the gap actually being this small.
- The UP road's endpoint note ("6k calls, dealers buy into strength") runs to within ~50px of the canvas edge tonight. The 10-16 gutter fix is holding but with no margin; worth a look before a longer note clips.

- Tonight's book (2026-10-26 map) named exactly ONE level: the 755 put wall, which is reported and never scored. `ceiling`, `brake`, `accel`, `shelf` and `cushion` were all null with netGEX at -$10.31B. The map therefore has zero scoreable levels tomorrow and will book another 0/0. Count how often a deeply negative book produces a no-level map; if it is common, the record is being built only on calm days, which is a selection problem, not a scoring one.
- The mirror of `triggerNote`: it fires when a trigger sits a rounding error from the close or the ELSE band is under half a typical day, but not when the band is absurdly WIDE. Tonight the band was 18.87 against a 5.62 typical day (3.4x) and the up trigger sat 2.5 typical days away, so the ELSE road was a near-certainty and both IF roads were tails, and nothing said so. Same honesty fix as 10-18, opposite end.
- The RANGE wave is drawn across the full forward panel and crosses both roads, so the "760 PIN / short gamma, so it chops hard" note sits underneath the DOWN road line. Readable, but the wave and the roads are fighting for the same middle band whenever the pin is near spot.
- Tonight's ELSE band was 2.00 wide against a typical day of 7.61, so the quiet road is about a quarter of a normal session and both IF roads are near-certain. `triggerNote` caught the down trigger being 0.37 from spot, but not that the band itself is far too narrow to be the default outcome. Count how often the band is under a third of a typical day.

- Label rows are reserved against other labels but not against the road polylines, and the halo shipped 10-27 hides that rather than solving it. A label whose preferred row is clear of every road is strictly nicer than one with a line behind it; tried road-aware placement tonight and the stacking pass (which only pushes down) undid it, and pushing further down walked into the RANGE line. The real fix is a placement pass that can move labels both ways and re-check, which is bigger than one night.
- Three of the last four nights the forward panel's crowding has come from the same place: two long notes (FLIP and BRAKE) both anchored to the left of dots that sit within ~2 points of each other. Consider dropping the FLIP waypoint's note when the flip and the brake are closer than half a typical day, since the IF row already says what the flip does.

- Both flip-band captions can now be suppressed in the same render (the RANGE name takes one row, a waypoint label the other), which leaves the shaded flip band on the chart with nothing naming it. Tonight only the ABOVE caption dropped. If both ever go, the band needs a fallback row or a one-word marker.
- The 10-29 flip audit logs `flips` {api, survivors, fullBook, tv} per night but nothing reads them yet. Once there are ~10 nights of it, check which of the four would have graded best; that is the empirical answer to the SKILL.md known-open about the sources disagreeing by ~3 points.
- The IF row now demotes a flip that is on price or net-losing, but the GRADER still scores it the same way either way. Tonight spot sat 0.66 over the flip, so the side it was scored on (floor, not ceiling) was close to arbitrary. Consider having the grader report rather than score the flip when `flipOnPrice` fires, the same logic the put wall already gets.
- Watch `byLevel` for the reverse problem too: ceiling is 2/2 and shelf 0/1, which are both too small to read. Do not act on any row until it has roughly as many tries as the flip's 10.

- Tonight's book named ONE scoreable level for tomorrow: `chartPin` 755, and only if the day grades RANGE. `ceiling`, `brake` and `cushion` were all null, the shelf is a trapdoor (reported, never scored), the put wall is a crowd (reported, never scored), the accelerant is not scored, and the flip sits 17.71 away against a typical day of 5.66, which is 3.1x and beyond REACH. That is the third deeply negative book in a row to produce a near-empty scoreable map, and the last graded session booked 0/0. Count it properly: if negative-gamma nights systematically produce no scoreable levels, the public record is being built only on calm books, which is a selection problem the hit rate cannot see.
- `brake` was undefined again tonight. Four of the last six maps now have no middle waypoint on the UP road; the gate-first ordering candidate above has had enough nights to stop being a hypothesis.

- The "THE LAST 3 SESSIONS" header and the "10m candles" sub-label are drawn over the top-left candles and the 770 axis label on a night where price opens near the top of the panel. Low stakes but it has been true every night this week.
- The marker fix only tests the turn labels against the divider. If the high and the low of a very tight session both print in the last hour, both right-align to the same x and could stack; they are separated by the day's range so it needs a range under about half a point to bite. Worth a guard if it ever shows up.

- `brake` was undefined again tonight and `ceiling`, `shelf` and `cushion` were all null, with netGEX at -$4.13B. That is the fifth deeply negative book in a row to name almost nothing scoreable: tomorrow's only scoreable levels are the 755 accelerant (not scored) and `chartPin` 755 on a RANGE day. The gate-first ordering candidate and the negative-book selection candidate are now the two oldest unaddressed items on this list and both have well past enough nights behind them.
- The up trigger 755 sits 0.65 over a 754.35 close against a typical day of 8.05, and the ELSE band is 5.00 wide against that same 8.05. Both the near-trigger and the narrow-band conditions were true (the early-return that caused only one to print shipped 2026-11-17; see Done).
- The wrapped note is capped at two lines and truncates with an ellipsis past that. Nothing has hit the cap yet; if a three-line note ever appears the right answer is probably a shorter note, not a third row.

- The record and the LAST CALL row can now disagree for one night after any grader change, because the row is recomputed live from `gradeEntry` while `record` sums the grades frozen in the ledger. Tonight that is deliberate and disclosed, but it is an invariant worth stating somewhere: if the two ever drift without a changelog entry explaining it, something is wrong.
- `byLevel.pin` now mixes checks booked under two different branch rules (the three pre-11-04 RANGE days that would not be RANGE today). The row is small enough that one stale check moves it visibly, 4/7 against 4/6. Consider stamping each check with the rule version that booked it, so the split can be read either way later without regrading anything.
- `expected` jumped from 8.05 to 14.76 tonight on the back of one +9.22 gap day, which widened the "beyond a typical day" band to +/- 14.76 and made every level on the board comfortably in reach. There is already a candidate asking whether `expected` is too SMALL after a gap; this is the same question from the other side. A yardstick that doubles off a single session is going to swing what counts as scoreable, and REACH is built on it.
- `brake` was undefined again tonight. That is now 5 of the last 7 maps with no middle waypoint on the UP road, and the gate-first ordering candidate above is the oldest unaddressed item on this list.

- 2026-11-05 moved 33.67 points against an `expected` of 14.76, which is 2.28x a typical day, and all three levels the map named broke. Every named level sat inside a normal day's reach by construction (REACH is 1.5x `expected`), so on a 2x+ session the map cannot help but miss everything. Tag each graded session with its move-over-`expected` ratio and check whether the misses concentrate above ~1.5x. If they do, the honest read is that the map describes normal days and says so, not that it is 48% accurate across all days.
- `expected` is now compounding the problem flagged on 11-04: it went 8.05 to 14.76 on the back of one +9.22 gap, and 11-05's 33.67 point slide will push it higher again on the next run. The yardstick is chasing the volatility it is supposed to measure, which widens REACH exactly when the book is least trustworthy. Worth checking a median over a longer window, or one that is not re-estimated after an outlier session.
- `brake` was undefined again tonight, 6 of the last 8 maps. No change to its standing as the oldest unaddressed item; noting the count so the streak is not lost.

- The blank-night count is the measurement; the fix is still open. A negative-gamma book routinely yields null `ceiling`, `brake` and `cushion`, so the map has nothing scoreable to say on exactly the days that move most. Either the WALL threshold is wrong for a negative book, or those nights need a level type that is scoreable on them.
- Tonight (2026-11-08 map for 11-09) is the sixth deeply negative book in a row with `ceiling`, `brake` and `cushion` all null. Scoreable tomorrow: the 748.03 flip (12.67 away against `expected` 14.76, inside REACH) and `chartPin` 735 on a RANGE day. The trapdoor, accelerant and put wall are all reported-only.
- `expected` is 14.76 again, still carrying the 11-05 33.67-point session. The 11-04 and 11-05 candidates about the yardstick chasing its own volatility are now both live at once: REACH is +/- 22.14, which is why the flip counts as scoreable tonight at 12.67 away.
- The UP road's endpoint note ("26k calls, dealers buy into strength") is flush with the right edge of the forward panel on the 11-09 map. The 11-03 gutter cap is holding but there is no visible margin left.
- "THE LAST 3 SESSIONS" and the "10m candles" sub-label are drawn over the opening candles again on the 11-09 map. Logged on 10-31 as well; it has been true most nights this week and is still cosmetic.

- The "`brake` is only computed when `gate` exists" candidate, carried since 10-21 and re-flagged on six nights as the oldest unaddressed item, is a MISDIAGNOSIS and should not be built. `gate` and `brake` use the identical predicate (`netGex > WALL`), so any strike that could be a brake also qualifies as a gate: a null brake under a non-null gate means there is exactly one qualifying strike, which is correct. Dumped tonight's ladder to confirm: the heaviest long-gamma strike above spot is 754 at $45M against a WALL of $128M, which is 35% of the bar and also under the $50M absolute floor. Nothing above spot qualifies, and the IF row's "no long-gamma strike above spot" is honest. The real mechanism is that `WALL = max(maxAbs * 0.28, 50e6)` is set off `maxAbs` over the WHOLE band, and on a put-heavy book that is a strike BELOW spot (tonight 745 at -$458M), so one large put raises the bar the call side has to clear. That is the same root as the negative-book selection candidate, not a separate bug. If anything ships here it should be a per-side threshold, and it needs a replay over the ledger first because it adds levels to past maps.
- The UP road's end note ("9k calls, dealers buy into strength") again reaches within ~55px of the right edge. The 11-03 wrap holds, but this is the fourth night running the gutter has had no margin.
- The "752 PIN / long gamma, so it settles" label sits directly under the DOWN road polyline when the pin is within a point or two of spot, which is the road-aware-placement candidate above showing up through the pin rather than through a waypoint.

- `expected` is now 19.99, up from 14.76 on 11-08 and 8.05 on 11-03: it has more than doubled in a week and REACH with it, so the band that decides what is scoreable is +/- 29.99 and the 755.70 flip counts as in reach at 5.78 away. Third night running on the yardstick-chasing-its-own-volatility candidates (11-04, 11-05). Worth picking one window and checking it against the ledger rather than logging the drift again.
- The spot label "749.92 now" has the DOWN road polyline drawn straight through it on the 2026-11-11 map, so the digits read broken at 1x. Same root as the road-aware-placement candidate above, but through the spot marker, which is not part of the waypoint stacking pass at all. Cheaper fix than the general one: the spot label could claim its row before the roads are drawn.
- The merged "UP - 750 ACCELERANT - PIN" note wraps to a second line that ends flush with the right edge of the canvas again (fifth night with no visible gutter margin). The 11-03 wrap is holding every night but has never had room to spare since the 10-26 pin merge started folding two descriptions into one note.

- `blankByGamma` returns null until a GRADED entry carries `netGEX`, and the first entry to carry it is the 2026-11-11 map. It can first return a number on 2026-11-13 and will not say anything until roughly 10 nights of it, so do not read the field before then. Past entries are deliberately not back-filled: the book is not recoverable from a stored map.
- The 2026-11-11 book is the first positive-gamma one in a long stretch (netGEX +$5.21B) and it immediately named four scoreable levels: brake 765, ceiling 770, cushion 754 and a real SHELF at 759, the first `shelfKind: shelf` since 10-22. The recent negative books named one scoreable level or none. That is the negative-book selection candidate confirmed from the other side in a single session, and it is the strongest argument yet that the WALL threshold, not the level set, is what goes wrong on a put-heavy book.
- `accel` is null on the 2026-11-11 map while `gate` and `brake` both exist, which is the mirror of the long-running brake-null observation and has the same root: the threshold is set off `maxAbs` over the whole band. Worth checking together with the per-side threshold idea, not separately.
- `expected` fell 19.99 to 12.55 in one session, having gone 8.05 to 14.76 to 19.99 over the prior week. Fourth data point on the yardstick-chasing-its-own-volatility candidates (11-04, 11-05, 11-08). REACH moved from +/- 29.99 to +/- 18.83 overnight with no change to the book, which means what counts as scoreable is swinging more than the levels are. Pick one window and replay it against the ledger.
- The DOWN road polyline is drawn through the "760 PIN / short gamma, so it chops hard" note and through the "759.84 now" spot label row on the 2026-11-12 map, the second night running for the spot label. The halo keeps both readable but this is the road-aware-placement candidate firing twice in one render.

- `record.downMarker` is 15 of 20 tonight, so the down road quotes an unscoreable level on three nights in four. The note now says so, but the underlying fact is unchanged: the DOWN road is mostly unfalsifiable, and 5 of the 6 blank sessions also walked DOWN. These are the same finding from two directions and should be worked as one. The real question is whether there is a scoreable down-side claim to make on a short-gamma book at all, or whether the honest answer is that the map has nothing to promise below spot when dealers are short.
- ~~`shelf` is 0/3 and `byLevel` has no row above 5 tries except the flip (15) and the pin (7) ... the flip's demotion rule should be generalised to every level type~~ SHIPPED 2026-12-13, see Done.
- `brake` null again (gate 765, accel 760), as predicted by the 11-09 misdiagnosis note: the WALL threshold is set off `maxAbs` over the whole band and the put side owns it on a negative book. The per-side threshold remains the biggest unshipped idea on this list and still needs a ledger replay before it can be built.
- The "22k calls, dealers buy into strength" note under the 760 ACCELERANT is crossed by the RANGE wave on tonight's render, and the "757 TRAPDOOR / PIN" note sits on the DOWN polyline. Third and fourth sighting of the road-aware-placement candidate; the halo keeps both readable.

- `record.goingIn` is 4 blanks of 11 thin sessions against 2 of 16 richer ones, which is the selection question finally pointed the right way round but on 27 sessions and a 2-vs-4 split. Do not publish it as a predictor. Re-read it at ~40 sessions; if it holds, the honest move is to say on the CHART, not only in the note, that tomorrow has almost nothing to be graded on.
- `gate` and `brake` were both undefined again on the 2026-11-16 map with netGEX at -$6.01B, so the only committed level is the flip, which is itself 6/16 and demoted out of the IF row. The per-side WALL threshold (set off `maxAbs` over the whole band, which the put side owns on a negative book) stays the biggest unshipped idea on this list and still needs a ledger replay first, because it adds levels to past maps.
- The note is now ~12 paragraphs before the roads even appear: rate, blanks, by-type, flip demotion, by-session, noise, link, last call. Each was added for a reason and none is wrong, but a reader meets eight caveats before the map. Worth a pass that orders them by what a new reader needs rather than by the date each was added.
- The UP road's end note ("9k calls, dealers buy into strength") is flush with the right edge of the 2026-11-16 canvas, sixth night running with no visible gutter margin.
- The DOWN road polyline is drawn through "short gamma, so it chops hard" under the 755 PIN label on the 2026-11-16 map. Fifth sighting of the road-aware-placement candidate; the halo keeps it readable.

- The 2026-11-17 book is the seventh deeply negative one in a row to commit nothing: `hard` is empty, `gate`, `brake`, `ceiling`, `shelf` and `cushion` are all null at netGEX -$10.02B, and the only scoreable item is `chartPin` 740 on a RANGE day. The flip at 765.11 sits 25.15 away against an `expected` of 12.55 (2.0x), beyond REACH, so it is not a claim either. The per-side WALL threshold stays the fix and still needs the ledger replay first.
- `scoreable.history` carries a `none` bucket (tonight 4 sessions, 2 blank) that nothing reads: when `hard` is empty the note falls through to the `thin` (<=1) bucket and says "of the 12 sessions that went in this thin, 5 ended up scoring nothing". A night with zero scoreable levels is thinner than the bucket it quotes, and the lumped number is the friendlier of the two (5/12 vs 2/4). Switch to the exact bucket once `none` has more than a handful of sessions; at four it is noise and the lumped figure is the better estimate.
- `expected` is 12.55 tonight after 19.99 on 11-11 and 8.05 on 11-03. Fifth data point on the yardstick-chasing-its-own-volatility candidates (11-04, 11-05, 11-08, 11-12), and nobody has yet picked a window and replayed it against the ledger. That replay is now the oldest unstarted measurement on this list.
- The "740 PIN / short gamma, so it chops hard" note sits on the DOWN road polyline on the 2026-11-17 map, and the UP road's end note ("29k calls, dealers buy into strength") is flush with the right edge for the seventh night running. Sixth sighting of road-aware placement; the halo keeps both readable.

- The 2026-11-17 map (for 11-18) was the EIGHTH deeply negative book in a row to commit nothing, and the per-side WALL replay it needed was blocked because the ledger stored levels but not the ladder they came off. That decision is made and shipped (see Done 2026-11-18): the surviving ladder is now stored per entry. The per-side threshold itself is still UNSHIPPED and still should not be built until there are enough stored ladders to replay it over. Do not count forward from 2026-11-18 as "enough" before roughly 20 nights.
- `expected` is 12.43 tonight (12.55 on 11-12, 19.99 on 11-11, 8.05 on 11-03). Sixth data point on the yardstick-chasing-its-own-volatility candidates (11-04, 11-05, 11-08, 11-12, 11-17) and still nobody has picked a window and replayed it. Unlike the per-side WALL replay this one IS possible off the ledger, because `expected` is computed from the price history and not from the book: it remains the oldest measurement on this list that is both unstarted and unblocked.
- The note's paragraph order (logged 11-16) was considered tonight and deliberately not shipped. Reordering the published note is the largest reader-visible change on this list and it trades against the honesty discipline: the record, its blanks and its caveats currently sit ABOVE the roads, and moving them under the map is the kind of call Michael should make rather than a nightly job. The narrower version that does not touch that ordering is to swap the by-session verdict (map vs $5, the actual claim) ahead of the by-type table (explicitly "something to watch, not a finding"), which keeps every dependency intact because the flip-demotion paragraph refers back to the by-type table with "Because of that record". Worth proposing to him as a yes/no rather than shipping unasked.
- `scoreable.history` still has a `none` bucket nothing reads: tonight `hard` is empty and the note falls through to the `thin` (<=1) bucket, saying "of the 13 sessions that went in this thin, 6 ended up scoring nothing" when a zero-level night is thinner than the bucket it quotes. The `none` bucket is at 4-5 sessions, still noise, and the lumped figure is still the better estimate. Unchanged from 11-17; re-read it at ~10.
- The "733 PIN / short gamma, so it chops hard" note sits on the DOWN road polyline again and the "EMPTY / 731 to 732, nothing here" label sits directly under it, and the UP road's end note ("15k calls, dealers buy into strength") is flush with the right edge for the eighth night running. Seventh sighting of road-aware placement; the halo keeps all three readable.

- The first stored ladder (2026-11-18 book, 21 strikes, 720 to 740) says the per-side WALL candidate would NOT have helped on this book, and that is worth knowing before anyone builds it. Every single strike in the band is negative: there is no long-gamma strike above spot at any threshold, so `gate` and `brake` are null because the call side is empty, not because one large put set the bar too high. The per-side idea is still live (it was diagnosed off the 11-09 book, where a positive strike existed at 35% of the bar), but it now has one real counter-example, and the replay has to separate "threshold too high" nights from "nothing positive on the board" nights or it will claim credit for the second kind.
- Now that the ladder is stored, the cheapest first read is not the per-side threshold at all: count, per stored night, how many strikes in the band carry positive netGEX. If deeply negative books routinely have zero, then no threshold change can make the map commit a level on them and the honest fix is a level type that works on a one-sided book, not a recalibration. One night is not a count; re-read at ~10.
- The ladder is stored in $M rounded to 2dp, keyed by strike. That reproduces tonight's WALL ($308.0M off a maxAbs of $1100.0M) exactly, but it is a lossy store: anything that later wants gross-vs-survivor gamma, open interest or per-expiry detail is not recoverable from it. If a replay needs those, the store has to widen before the clock starts, not after.
- The UP road's end note ("11k calls, dealers buy into strength") is flush with the right edge on the 2026-11-19 map, ninth night running with no visible gutter margin.
- `expected` is 12.43 tonight. Seventh data point on the yardstick-chasing-its-own-volatility candidates (11-04, 11-05, 11-08, 11-12, 11-17, 11-18) and still nobody has picked a window and replayed it. It is still the oldest measurement on this list that is both unstarted and unblocked, and it is now the ONLY one in that state: the per-side WALL replay stopped being blocked tonight.

- A note wrapped to the narrow in-panel column now takes three lines (tonight the 715 trapdoor's merged pin note). The stacking pass pushed EMPTY and the 710 put wall label down a row each and everything still fits, but three lines is the most this column can hold before the labels below it start walking off the bottom clamp. If a four-line note ever appears the answer is a shorter note, not a fourth row.
- `scoreable tomorrow` is 0 levels again (plus `chartPin` 715 on a RANGE day) with `gate`, `brake`, `ceiling` and `cushion` all null at netGEX -$11.27B. That is the ninth deeply negative book in a row to commit nothing. Blanks are now 10 of 31 graded sessions, so a third of the record is days the map had nothing to be wrong about, and 8 of those 10 walked DOWN.
- `expected` is 14.37 tonight, up from 12.43 on 11-18. Eighth data point on the yardstick-chasing-its-own-volatility candidates (11-04, 11-05, 11-08, 11-12, 11-17, 11-18, 11-19) and still nobody has picked a window and replayed it. It is still the oldest measurement on this list that is both unstarted and unblocked.
- The last graded session (11-19) whipsawed both roads, which is the third WHIPSAW verdict in the record. Worth counting against the 11-19 UP-road ordering item above: a road that goes up and then down is a whipsaw by construction, and the chart should not be able to draw one as the UP case.

- The 2026-11-20 book is the TENTH deeply negative one in a row to commit nothing: `hard` is empty, `gate`, `brake`, `ceiling`, `shelf` and `cushion` are all null at netGEX -$5.54B, and the only scoreable item is `chartPin` 690 on a RANGE day. The 733.68 flip sits 42.81 away against an `expected` of 14.37, 2.98x a typical day and far outside REACH, so it is not a claim either.
- Second stored ladder (2026-11-20 book, 19 strikes, 690 to 708) and it is the same shape as the first: every single strike in the band is negative, the heaviest thing above spot is 699 at -$2.63M. Two for two that the per-side WALL candidate would have changed nothing, because the call side is empty rather than under-weighted. The replay still has to separate "threshold too high" nights from "nothing positive on the board" nights, and on the evidence so far the second kind is the common one.
- `record.blankByBranch` is DOWN 9, UP 1, WHIPSAW 1 across the 11 blank sessions. The note has said "9 of the 11 walked the DOWN road" since 11-20, but the underlying asymmetry keeps getting worse, not better: nine straight negative books have had nothing to promise below spot. This and the `downMarker` candidate are one question and it is now the largest honest gap in the product, not a reporting nit.
- `expected` is 14.37 again, unchanged from the 11-19 map. Ninth data point on the yardstick-chasing-its-own-volatility candidates (11-04, 11-05, 11-08, 11-12, 11-17, 11-18, 11-19). It remains the oldest measurement on this list that is both unstarted and unblocked: `expected` comes off the price history, not the book, so it can be replayed over the ledger without waiting for anything.

- `record.upMarker` shipped tonight at 17 of 33 and `record.downMarker` is 22 of 27. On most nights BOTH IF rows quote a level the grader never scores, which means the roads a reader acts on are mostly unfalsifiable and the record rests on the flip and the RANGE pin. Count the nights where up AND down are both unscoreable; that is the selection problem in its sharpest form, and it is the same finding as the blank-session and negative-book candidates rather than a new one. (Shipped 2026-12-03 as `record.bothMarker`, 20 of 33; see Done.)
- The 2026-11-23 session is the accelerant's own physics being right and unmeasured: the map named accel 695 on a -$5.54B book with spot 690.87, price closed 722.51 (2.2 typical days up), and the session booked 0/0 because every named level was reported-only. If the accelerant is to stay unscoreable, fine, but it may deserve a claim of its own SHAPE rather than a ceiling's: "a close above the accelerant finishes at least one typical day above spot" is falsifiable and is what the short-gamma read actually predicts. Do not build it off this one session; count how often a close above `accel` is followed by a big up day over the ledger first.
- `expected` is 28.51 tonight, up from 14.37 on 11-20, after 12.55 (11-17), 19.99 (11-11), 14.76 (11-08) and 8.05 (11-03). It has now more than tripled and halved inside three weeks, and REACH with it is +/- 42.77, which is why a flip 8.99 away counts as comfortably scoreable. Sixth data point on the yardstick-chasing-its-own-volatility candidates (11-04, 11-05, 11-08, 11-12, 11-17) and still the oldest unstarted measurement on this list. Pick one window, replay it against the ledger, and stop logging the drift.
- The UP road's end note ("6k calls, dealers buy into strength") is flush with the right edge of the canvas again on the 2026-11-24 map. The 11-03 wrap holds but the gutter has had no visible margin for well over a week now; this is a standing cosmetic note, not a new one.
- Noticed in the 2026-11-24 dry run: the down-road caveat and the new up-road caveat now print as two consecutive paragraphs with near-identical structure ("short-gamma strike ... the map draws it as a marker ... the record never scores it"). Both are true and each names a different level, but this is the same repetition the 11-17 flip change was shipped to fix, one layer up. If both fire on most nights, fold them into one sentence naming both roads rather than two paragraphs.

- The UP road's bezier still arcs above its own last waypoint between stops (carried from 2026-11-22). The 2026-11-25 sort means a road no longer DOUBLES BACK, so the overshoot is now bounded by the gap between consecutive waypoints instead of by the whole road, but `smooth()` can still bulge a couple of points past a stop it is arriving at. Capping the control point is still the fix; it is much smaller stakes now.
- The road name now hangs on the road's outermost waypoint, which on a night when that stop is beyond REACH will be a dimmed `*` label. Tonight the 733.94 flip was in reach so it did not come up. Watch for the first night the UP or DOWN name lands on a faint dot: the 2026-11-19 note wanted the name kept on the furthest IN-REACH stop instead, which was not built because it detaches the name from the end of the line it is naming. Decide it off a real render, not in the abstract.
- The y-domain now includes every drawn level, so a far-away flip stretches the price axis and squashes the candles: tonight the axis runs 685-735 where the strike band alone is 708-729, and the last three sessions are drawn through roughly half the panel height. That is the correct trade (a drawn dot must be in frame) but if a flip ever sits 40 points out the history panel becomes unreadable. The out is to drop a beyond-REACH waypoint from the road rather than to stretch the axis for it.
- `expected` is 28.51 again tonight, unchanged from the 2026-11-24 map. Tenth data point on the yardstick-chasing-its-own-volatility candidates (11-04, 11-05, 11-08, 11-12, 11-17, 11-18, 11-19, 11-22, 11-24). REACH is +/- 42.77, which is why the 733.94 flip counts as a scoreable level at 15.36 away. Still the oldest measurement on this list that nobody has replayed.
- The 2026-11-24 map's book is the eleventh negative one in a row to commit almost nothing: `gate`, `brake`, `ceiling`, `shelf` and `cushion` are all null at netGEX -$4.06B and the only scoreable level is the flip, which is itself 6/16 and demoted out of the IF row. `scoreable.history` now reads 18 thin sessions of which 11 scored nothing.
- The 'ABOVE THE FLIP / dealers brake' caption is suppressed on tonight's render because the UP road's own FLIP label took that row. That is the documented yield, and the flip is named in the label that displaced it, so nothing is lost. Worth re-checking once the flip sits mid-panel again rather than at the top.

- `expected` is 28.51 going into a 13:00 ET close. A half session has roughly half the hours the yardstick is measured over, so REACH (+/- 42.77) and the "typical day" line both overstate what 2026-11-27 can travel, and the 728.93 flip counted as a scoreable level at 12.23 away partly because of it. Do NOT scale `expected` by session length off one day: add the half-day flag to the ledger entry first (it is in the sidecar now but not in `SPY.json`) and see how the three or four half days a year actually grade before touching the yardstick. This is the eleventh data point on the yardstick candidates (11-04, 11-05, 11-08, 11-12, 11-17, 11-18, 11-19, 11-22, 11-24) from a new direction.
- Tonight is the twelfth negative book in a row to commit almost nothing: `gate`, `brake`, `ceiling`, `shelf` and `cushion` are all null at netGEX -$2.68B, and the only scoreable level is the 728.93 flip, itself 6/16 and demoted out of the IF row. Blanks are 14 of 35 graded sessions and 11 of the 14 walked DOWN. Unchanged from 11-24 except the count.
- The "gap -8.09" label at the 11-24 session break is drawn over its own orange gap line on tonight's render. Readable, lowest possible stakes, first sighting.

- The 2026-11-27 map was drawn from the 2026-11-25 close, so the book is a calendar day older at the open than on any ordinary night, and nothing in the ledger records that. Store the gap between `asOf` and the session the entry maps (in sessions and in calendar days) so holiday-eve maps can be split out when the sample is big enough to ask whether a two-day-old book grades worse. Pairs with the half-day flag candidate above; both are "this entry is not a normal night" markers and should land together.
- The poster's own protection against re-posting a map is the 20-hour sidecar age check, not anything that knows which session the sidecar is for. It happens to cover the holiday case (last night's sidecar was ~24h old tonight) but it would not cover a run 19 hours later. Low priority now that the tool refuses to rebuild, but the poster still cannot tell "this sidecar is for a session I have already posted" from "this sidecar is fresh".

- The 2026-11-29 book is the first POSITIVE one in twelve runs: netGEX +$2.47B, banner reads POSITIVE GAMMA, and `scoreable.hard` is 2 levels (723.61 flip, 722 cushion) plus the 730 pin on a RANGE day. Every "twelfth negative book in a row to commit nothing" candidate above is about the negative regime; this is the first night in three weeks that can test whether a positive book actually commits more. Do not conclude anything from one; count `scoreable.hard` by netGEX sign once there are ~10 positive books.
- `expected` collapsed from 28.51 (11-24 through 11-27) to 12.26 on the 2026-11-29 book, a halving in one step after it had tripled three weeks earlier. Twelfth data point on the yardstick-chasing-its-own-volatility candidates (11-04, 11-05, 11-08, 11-12, 11-17, 11-18, 11-19, 11-22, 11-24, 11-27). REACH moved from +/- 42.77 to +/- 18.39 overnight, which changes which levels are scoreable at all. It is STILL the oldest unstarted, unblocked measurement on this list and the swing is now large enough that the ledger's own scoreable counts are partly an artifact of it. Pick a window, replay it.
- Both IF triggers sit inside 1.4 points of spot tonight (up 730 is +1.32, down 728 is -0.68, against a typical day of 12.26). `triggerNote` fires and says so, which is correct, but a night where BOTH roads fire at the bell means the ELSE band is 2 points wide and the map has effectively made no branch call. Worth counting: how often is the UP-to-DOWN trigger span under a quarter of `expected`? If that is common, the three-road frame is not describing those sessions and a "no branch" verdict may be more honest than an ELSE.
- The UP road's end note ("43k calls, dealers buy into strength - short gamma, so it chops hard") reaches the right edge of the canvas on the 2026-11-29 map and the first line has no visible gutter at all. This is the standing right-edge candidate (logged 11-19, 11-24) but tonight is the longest that note has been, because the accelerant and the pin merged into one label. If it ever clips rather than wraps, shorten the merged note rather than widen the canvas.
- The "gap +8.53" label at the 11-27 session break overlaps its own orange gap line, same as the "gap -8.09" sighting on 11-27. Second sighting, so it is not a one-off render: the gap label needs an offset away from the line it annotates. Lowest stakes on the list.

- The yardstick is now a 10-day median (shipped 2026-12-01) but nothing re-checks it. Re-run the replay after ~20 more live sessions, especially across a volatility regime change: 10 was chosen on a sample whose realized excursions ran 1.52 to 38.17, and the right window in a quiet tape may be longer. The script is small enough to re-derive; keep the method (score the yardstick on its own accuracy, never on the hit rate).
- `expectedSources` now carries both yardsticks per entry. Once there are ~15 entries, check whether the sessions the old intraday number would have called out-of-reach are the ones that graded worst. That is the honest test of whether the change bought anything beyond stability, and it needs no new data.
- The 11-30 session is the fifteenth blank of 37 and the eleventh of those to walk the DOWN road. Unchanged from 11-27 except the count; the negative-book and `downMarker` candidates above are still the largest open question and are now ten sightings deep.
- The "gap +5.72" label at the 11-30 session break is drawn over its own orange gap line, as is "gap +8.53" at 11-27. Third and fourth sightings (11-27, 11-29), so the gap label plainly needs an offset away from the line it annotates. Still the lowest stakes on the list, but it is now the most-repeated cosmetic note that has never been fixed.
- Tonight the up trigger is 2.34 over spot and the down trigger 0.66 under, an ELSE band of 3.00 against a typical day of 14.55, which is a fifth of it. Second consecutive night the band is under a quarter of `expected` (11-29 was 2.00 against 12.26). The 11-29 candidate asking how often that happens now has a count to start from: it is not rare.

- The flip caveat shipped 2026-12-02 only covers the flip. `shelf` is 0/3 and `pin`
  4/7; if either row reaches ~10 tries while still net-losing, the same sentence should
  generalise to "the level being graded with the worst record" rather than staying
  hardcoded to the flip. Do not generalise it before the rows are big enough to rank.
- The 2026-12-02 book has `accel` undefined while `brake` 740 exists, the mirror of the
  long-running brake-is-undefined streak. Worth checking whether the same gate-first
  ordering drops the accelerant on positive-gamma nights the way it drops the brake on
  negative ones.
- The 740 BRAKE / PIN note ("wicks through, closes under · long gamma, so it settles")
  wraps to two lines and the first line starts flush against the panel divider, running
  under the green UP road for most of its width. The halo keeps it legible but this is
  the widest note the forward panel has drawn; a brake and pin sharing one dot doubles
  the label text.
- `flips` on the 2026-12-02 entry reads api 726.77, survivors 782.62, full book 741.68,
  tv null. The survivors figure is 43 points over spot, which is not a plausible flip
  and suggests the survivors-only proxy degenerates on a positive-gamma book rather
  than simply disagreeing by a few points. Check that before the SKILL.md "review once
  ~15 entries have it" audit treats all four sources as comparable.

- `flips` survivors on the 2026-12-03 book reads 794.89 against a 738.86 spot, 56 points
  over, after 782.62 (43 points over) on 12-02. Second sighting, both on positive-gamma
  books, so the degenerate-proxy suspicion from 12-02 now has two data points rather
  than one. Do not include `survivors` in the SKILL.md four-source audit until this is
  explained; a number that large is not a disagreement, it is a broken estimate.
- `accel` was undefined again on the 2026-12-03 book while `brake` 743 and `gate` 745
  both exist. Second consecutive night, which is the mirror the 12-02 candidate asked
  about: on a positive-gamma book the short-gamma strike above spot is squeezed out the
  same way the long-gamma one is on a negative book. Worth checking the per-side WALL
  candidate against both at once rather than as two separate ordering bugs.
- `bothMarker` is 20 of 33 on the night it shipped, which means the sharpest honest
  number the note carries is also one of its largest. Watch whether it falls as the
  book regime changes; if it stays near two thirds over the next 20 sessions, the
  conclusion is that the three-road frame mostly names markers and the fix is upstream
  of any reporting, not another count.
- The compose-vs-compose_short audit (12-03 candidate) is resolved except for one
  decision: `--style long` still exists and nothing calls it. Everything in it that is
  not now in the short note is a deliberate omission documented in the short note's
  docstring and carried on the record page (the nightly history line, the by-type
  `byLevel` table and its worst-carrier sentence, the flip-demotion explainer in its
  long form, and the `scoreable.history` thin/rest/none counts). The remaining work is
  to delete `compose` and the `--style` flag, or to state in the docstring that the long
  style is a debugging view and not a publishing path. Deleting it is the cheaper
  long-run answer and nothing depends on it, but it is a ~300-line removal, not a
  20-minute one.
- `flips.survivors` on the 2026-12-04 book reads 832.16 against a 739.27 spot, 93 points
  over, after 794.89 (56 over) on 12-03 and 782.62 (43 over) on 12-02. Third consecutive
  sighting and the error is growing, all three on positive-gamma books. Treat the
  survivors proxy as broken rather than disagreeing until it is explained, and keep it
  out of the SKILL.md four-source flip audit.
- `blankByBranch` is now published, which means the DOWN-road lean is a number a reader
  can watch. It is 11 of 15 and has been the majority road all month; if it keeps
  climbing the honest follow-up is the long-standing question of whether the map has any
  scoreable down-side claim to make on a short-gamma book, not another count.
- The "EMPTY / 736 to 739, nothing here" note on the 2026-12-04 map sits directly under
  the DOWN polyline, and the RANGE wave crosses the UP road twice between the pin and
  the brake. Both are the road-aware-placement candidate again; the halo keeps them
  readable.

- `flips.survivors` is null on the 2026-12-06 book (netGEX -$6.17B), after 832.16,
  794.89 and 782.62 on the three positive-gamma nights before it. So the survivors
  proxy has now produced either an absurd number or no number at all on four
  consecutive nights and has never once been usable. The 12-02/12-03/12-04 candidates
  asked whether it degenerates on positive books; the answer looks broader than that.
  Keep it out of the SKILL.md four-source flip audit until it is explained.
- `gate` and `brake` are both undefined again on the 2026-12-06 book at netGEX
  -$6.17B, the first negative book since 11-27. The positive stretch (11-29 to 12-04)
  named real levels every night and `byLevel.brake` is now 6/7 off it; the negative
  regime goes straight back to committing one level or none. That is the clearest
  statement yet of the long-running negative-book candidate: the problem is not the
  WALL threshold in general, it is that a short-gamma book has no long-gamma strike
  for the map to name.
- The only scoreable level on the 2026-12-06 map is the 736.92 flip, which is also the
  worst row in `byLevel` at 8/19. So tomorrow's entire grade rests on the level type
  with the losing record, and the note says both facts in consecutive paragraphs
  without joining them. The 12-04 candidate about generalising the flip caveat to
  "the level being graded with the worst record" is the right home for this; do not
  write a one-off sentence for the single-level case.
- `byLevel.brake` is 6/7 after the positive-gamma week. If it reaches MIN_LEVEL_ROW
  (10) while still net-winning, it is the mirror of the flip caveat and the note could
  say when a level being graded is AHEAD in its own record. Hold until 10 tries; the
  same ranking caution that gated the flip sentence applies here.
- The "UP - 736.92 FLIP / dealers stop chasing, start braking" note runs to the right
  edge of the 2026-12-06 canvas with the final word touching it. Standing right-edge
  gutter candidate (11-19, 11-24, 11-29 and most nights since); tonight is the first
  render where a word looks clipped rather than merely flush. Cosmetic, IMPROVE.md
  only, but it has crossed from tight to actually touching.

- The published note carried two different "21"s in consecutive sentences on the
  2026-12-07 map: `bothMarker` 21 of 36 graded sessions with both roads unscoreable,
  and 21 sessions that went in this thin. Both numbers are right and the collision is
  a coincidence of tonight's counts, but the two sentences sit in the same paragraph
  and a reader has no way to tell them apart. If it recurs, the fix is to name the
  denominator in each ("21 of 36 sessions" / "21 of the 42"), not to drop either.
- `gate` and `brake` are both undefined again on the 2026-12-07 book at netGEX
  -$5.80B, the second consecutive negative night after the 12-06 one. Unchanged from
  12-06 except the count: the negative regime names one level or none, and tomorrow's
  entire grade again rests on the flip, the worst row in `byLevel` at 8/19. Two nights
  running is not yet a stretch; the 12-06 note that the generalisation candidate is the
  right home for the single-level case still stands.
- `flips.survivors` is null again on the 2026-12-07 book, the fifth consecutive night
  the proxy has produced either an implausible number or none at all. Keep it out of
  the SKILL.md four-source flip audit.
- `record.blank` is 16 of 42 with 12 of those on the DOWN road, and `bothMarker` is
  21 of 36. Nothing new; logging the counts so the streak is not lost.
- The "UP - 735.73 FLIP / dealers stop chasing, start braking" note and the
  "DOWN - 715 PUT WALL / 62k puts. the fight is here" note both end flush with the
  forward panel's right edge on the 2026-12-07 map, as does the "BELOW THE FLIP /
  dealers chase" regime caption. Standing right-edge gutter candidate; this is the
  second night running (12-06) that a word has looked like it is touching rather than
  merely close. Cosmetic, but three captions at the edge in one render is the most it
  has ever been.


- Third consecutive negative book (netGEX -$2.34B, -$5.80B on 12-07, -$6.17B on 12-06)
  with `gate` and `brake` both undefined. Tomorrow's entire grade again rests on the
  733.16 flip, the worst row in `byLevel` at 8/19. Three nights running is now a
  stretch, not a coincidence; the negative-book candidate and the 12-04 generalisation
  candidate are the same finding and `byLevel` still has only one row at 10+ tries, so
  neither can ship yet.
- `record.blank` is 17 of 43 and blanks by road are DOWN 13, UP 3, WHIPSAW 1. The DOWN
  road is 76% of every blank session. Unchanged from 12-07 except the count.
- `flips.survivors` is null for the sixth consecutive night. Keep it out of the
  SKILL.md four-source flip audit.
- `GUT_PAD` (shipped 2026-12-09) is reserved in `gutterNeed` and `availW`, but the two
  flip-band regime captions and the LAST CALL / IF rows still carry their own hardcoded
  `- 10` inset. They agree closely enough that nothing looks wrong, but there are now
  two constants meaning "right-edge margin". Fold the captions onto `GUT_PAD` the next
  time anything in that block is touched.
- The 2026-12-09 book is the FOURTH consecutive negative one with `gate` and `brake`
  both undefined (netGEX -$3.81B, after -$2.34B, -$5.80B, -$6.17B). Tomorrow's whole
  grade again rests on the 733.08 flip, the worst row in `byLevel` at 8/19. Four nights
  running; the negative-book candidate and the 12-04 generalisation candidate remain the
  same finding and still cannot ship on one 10+ row.
- `record.blank` is 18 of 44 and blanks by road are DOWN 14, UP 3, WHIPSAW 1. The DOWN
  road is now 78% of every blank session, up from 76% on 12-08. Unchanged except the count.
- `flips.survivors` is null for the seventh consecutive night. Keep it out of the
  SKILL.md four-source flip audit.
- The "EMPTY / 716 to 719, nothing here" note sits directly under the DOWN road polyline
  on the 2026-12-09 map and its leader line crosses the road a few pixels above the
  text. Same road-aware-placement candidate as every prior sighting; the halo holds.
- The gap-label scorer treats a candle as a hit if its full high-to-low box crosses the
  label band, which over-counts a long wick that only grazes it. Good enough at three
  gaps a night, but if the label ever picks an obviously worse side, the wick/body
  split is the first thing to look at.

- The IF row's reach tail (shipped 2026-12-10) covers the flip only, because the flip
  is the only number in the UP prose that is not a strike and so the only one that
  routinely lands past REACH. The DOWN rule quotes `shelf`, `cushion` and `floor`, all
  of which come off the strike ladder inside `spot +/- BAND`, so they cannot currently
  be out of reach. If BAND is ever widened, that assumption breaks and the same tail
  needs to go on the down side; check it before touching BAND.
- The UP `cond` can still fall through to `up through the ${upTrigger} flip` with no
  reach tail on it, so an out-of-reach flip could head the IF row with nothing marking
  the distance. It did not fire on any of the 10 historical far-flip nights (`accel`
  was non-null each time, so the cond led with the accelerant) and did not fire
  2026-12-10 either. Left alone deliberately: the tail belongs in the sentence, not in
  the "IF it goes" header, and the right fix if it ever fires is probably not to quote
  an unreachable level as a trigger at all.
- `flips.survivors` is null for the eighth consecutive night on the 2026-12-10 book
  (netGEX -$6.87B). Keep it out of the SKILL.md four-source flip audit.
- The 2026-12-10 book is the FIFTH consecutive negative one with `gate` and `brake`
  both undefined (netGEX -$6.87B, after -$3.81B, -$2.34B, -$5.80B, -$6.17B). This one
  goes further than the four before it: the flip is ALSO past REACH, so the map commits
  nothing scoreable at all except the 705 pin on a RANGE day. The negative-book
  candidate is now five nights deep and this is its worst case.
- `record.blank` is 19 of 45 and blanks by road are DOWN 15, UP 3, WHIPSAW 1. The DOWN
  road is 79% of every blank session, up from 78% on 12-09. Unchanged except the count.
- The "705 PIN / short gamma, so it chops hard" note and the "EMPTY / 701 to 703,
  nothing here" note both sit on the DOWN road polyline on the 2026-12-10 map, and the
  green UP road crosses "6k calls, dealers buy into strength" under the 710 ACCELERANT.
  Three sightings of the road-aware-placement candidate in one render, which is the
  most it has produced on a single night. The halo holds all three.


- `leadDemoted` was empty on the night it shipped and will stay empty until a level
  type crosses. `shelf` at 0/3 is the first candidate and needs two more tested shelves;
  `ceiling` at 2/3 is the second. Watch for the first non-empty `leadDemoted` line in
  the run output and check that night's IF row by hand, because no live night has
  exercised the fall-through yet.
- The generalised rule can now demote a SCORED level type down to an UNSCORED one
  (cushion -> put wall, ceiling -> accelerant). That is the flip precedent followed
  honestly, but it makes the road less falsifiable on exactly the nights the record
  says the map is worst, which is the `downMarker` / blank-session selection candidate
  arriving from a third direction. If `leadDemoted` ever contains `cushion`, re-read
  that cluster before the demotion ships another blank night.
- The 2026-12-11 session graded 0/0 tested: the 2026-12-10 map's only scoreable item
  was `chartPin` 705 on a RANGE day and the session took the UP road, so there was
  nothing to check. `record.blank` is 20 of 46, blanks by road DOWN 15, UP 4,
  WHIPSAW 1. The DOWN road is 75% of blanks, down from 79% on 12-10 only because this
  blank walked UP. Unchanged otherwise.
- The 2026-12-13 book (for 12-14) is the SIXTH consecutive negative one with `gate` and
  `brake` both undefined (netGEX -$1.59B, after -$6.87B, -$3.81B, -$2.34B, -$5.80B,
  -$6.17B). Unlike 12-10 the flip is back inside REACH (711.96, 6.60 up), so there is
  one scoreable level plus the 706 pin on a RANGE day. The negative-book candidate is
  six nights deep.
- `flips.survivors` is null for the ninth consecutive night. Keep it out of the
  SKILL.md four-source flip audit.
- netGEX is -$1.59B, the shallowest negative book in this six-night run by a factor of
  about four. Worth watching whether `gate` and `brake` come back as the book crosses
  back toward flat, which would be the cleanest natural test of the per-side WALL
  candidate without building anything.
- The DOWN road polyline is drawn through "short gamma, so it chops hard" under the
  706 PIN label on the 2026-12-13 map, and the "EMPTY / 701 to 705, nothing here" note
  sits just under it. Another sighting of the road-aware-placement candidate; the halo
  holds both.
- "THE LAST 3 SESSIONS" and the "10m candles" sub-label are drawn over the opening
  candles again. Logged repeatedly since 10-31; still cosmetic, still true most nights.

- A chain of `===` tests against nullable operands is a crash class, not a one-off.
  Tonight's `cond` bug was `null === null` matching an arm whose operand was also
  null. Audit the rest of the file for the same shape: any `x === y ? y.foo` where
  both sides can be null needs a `x == null` arm first. `upKind` and `downKind`
  already have it, `cond` did not. Cheap grep, worth doing once properly rather
  than one crash at a time.
- ~~The UP `cond` fell through to a bare `higher` ... a road with no trigger
  probably should not print an IF row at all, or should say out loud that the
  book names nothing above spot. Decide which before it recurs.~~ SHIPPED
  2026-12-21, see Done: it recurred on the 12-21 book (both chains emptied by
  demotion) and the decision was the third option, keep the level and drop the
  assertion.
- The road-name-on-a-dimmed-waypoint case flagged 2026-11-25 FIRED tonight: the UP
  road's name label is "UP - 726.81 FLIP *", so the road is named after a level the
  map itself dims and never scores, 3.7 typical days away. Check whether the name
  should hang on the outermost IN-REACH waypoint instead.
- The y-domain stretched to 690-725 to include the 726.81 flip while the strike band
  in play is 690-698, so the three sessions of candles are squashed into the top
  third of the left panel. Second sighting of the 2026-11-25 y-domain candidate and
  the worst one yet, because tonight the far level is 29.48 points away.
- The 2026-12-14 book is the SEVENTH consecutive negative one with `gate` and `brake`
  both undefined (netGEX -$7.44B, after -$1.59B, -$6.87B, -$3.81B, -$2.34B, -$5.80B,
  -$6.17B), and tonight `accel` is null too, which is new. Scoreable tomorrow: zero
  levels, plus the 698 pin on a RANGE day. The 12-13 note wondered whether `gate`
  and `brake` would return as the book crossed back toward flat; it did the opposite,
  going from -$1.59B to -$7.44B in one session.
- ~~`flips.survivors` is null for the tenth consecutive night. Keep it out of the
  SKILL.md four-source flip audit~~ WITHDRAWN 2026-12-20: it is null on a negative
  book, which is a finding about the book, not a missing source. See below.
- `record.blank` is 20 of 47 and blanks by road are DOWN 15, UP 4, WHIPSAW 1. Both
  roads were unscoreable on 26 of 41 sessions. Unchanged except the count.
- The "697.33 now" spot label, the "short gamma, so it chops hard" note under the 698
  PIN and the DOWN road polyline all occupy the same band on the 2026-12-14 render.
  The halo keeps all three readable but this is the road-aware-placement candidate
  again, now with three elements in one spot rather than two.

- **Is the DOWN-road blank rate a sampling artefact or a modelling statement?**
  (new 2026-12-15, now measurable). With `sessionsByBranch` shipped the split is
  computed every night: DOWN blanks 16/26, every other road 5/22. If that gap
  persists once the book comes off this run of deeply negative readings, the map
  structurally has nothing scoreable to say on the days price falls, which is a
  level-selection problem and not a counting one. Track the two rates; do not
  publish the per-road HIT rates (DOWN 8/19) until DOWN has roughly as many tries
  as the flip's 20, because conditioning on the outcome is the `bySize` trap.
- ~~Drop `flips.survivors` from the SKILL.md four-source flip audit. It has been
  null for eleven consecutive nights ...~~ WITHDRAWN 2026-12-20: it returned
  738.68 on a positive book. See the survivors entry at the bottom of this list.
- Settle the road-name-on-a-dimmed-waypoint question (open since 2026-11-25,
  fired 12-14 and 12-15). Two options only: hang the road name on the outermost
  IN-REACH waypoint and accept the duplicate label, or leave it where it is and
  consider the existing dimming plus `*` sufficient. Pick one and close it; the
  sighting has been re-logged three times without a decision.

- ~~The `scoreable` paragraph has two independent branches (`hard` / `else`) that
  each assemble their own sentence ... audit the other paired-branch captions in
  `post_gamma_note.py` the same way~~ AUDITED AND SHIPPED 2026-12-20, see Done:
  found `bothMarker` on the common path only. One finding from the same audit is
  still open (the long caption's "all short-gamma markers"), logged below.
- `scoreable.history` counts `none` nights (12 through 2026-12-16) but does not
  record whether those nights carried a soft pin, so there is no direct count of
  how often the dropped-pin sentence shipped. A proxy over the ledger (all of
  flip/brake/gate/shelf/cushion/accel null, chartPin set) finds 2 live nights, 1
  of which ended with a pin grade recorded. Worth storing the soft count in the
  ledger so the question is answerable without a proxy.
- Road-name-on-a-dimmed-waypoint fired a fourth time on 2026-12-16 (UP road, the
  721.02 flip, the only waypoint on that road). Note that on a night with zero
  in-reach levels the "hang it on the outermost in-reach waypoint" option has no
  target at all, so that option needs a fallback before it can be chosen. Decide.
- ~~`flips.survivors` null for the twelfth consecutive night (2026-12-16). The
  SKILL.md drop is still unshipped.~~ WITHDRAWN 2026-12-20, see below.

- The LAST CALL panel recomputes the prior session from bars every run rather than reading its stored grade; a stored v2 branch now wins (2026-12-17), but `hits`, `total`, `checks` and the drawn green/red levels are still live-computed off today's code. The branch was the only one that could diverge tonight, but any future change to `level()`, `tol` or the scoring predicate will restate an already-published session the same way. The durable fix is to publish the stored check list and keep the live computation only for the drawing; it needs the stored `checks` to carry `dist`/`thru`/`tested`, which they do not yet.
- Count `scoreable.hard` by netGEX sign across the stored ladders. Three positive books (11-11, 11-29, 12-17) have each named 2-4 levels on the night they appeared, against one or none through the negative stretches. That is now enough sightings to state as a measured split rather than an anecdote, and it is the cheapest honest read on the long-running negative-book candidate.
- A `shelf` 0.05 under spot (2026-12-17) satisfies `triggerNote`, so the caption tells the reader the DOWN road fires on the open. Check whether a first waypoint inside a few cents of spot is a claim at all or just the close restated, and whether it should be skipped in favour of the next level down.
- Cosmetic: the spot price label and the first DOWN waypoint label collide at the road origin when that waypoint is within ~0.1 of spot ("719.05719 LAST SHELF" on 2026-12-17). The right-gutter DOWN subtitle also runs to the frame edge on the same chart.

- **`flips.survivors` is NOT a dead source.** It returned 738.68 on 2026-12-20
  after thirteen consecutive nulls, on the first strongly positive book in a
  while (+$10.30B). Both candidates above asking to drop it from the SKILL.md
  four-source flip audit are WITHDRAWN: the honest statement is that it is null
  on a negative book, not that it does not exist. More interesting is the gap it
  came back with: api 708.96 against survivors 738.68 and fullBook 738.68, which
  is 29.72 points. SKILL.md still describes the source disagreement as "about 3
  points". With spot at 727.39 the two sources do not even agree on which side
  of the flip price is sitting. That is the biggest open question on the flip
  and it is now measurable rather than theoretical.
- 2026-12-20 is the FOURTH positive-gamma book (+$10.30B, after 11-11, 11-29,
  12-17) and it named three scoreable levels (727 shelf, 728 brake, 730 ceiling)
  plus the 728 pin, against zero or one through every negative stretch. The
  "count `scoreable.hard` by netGEX sign across the stored ladders" candidate now
  has four positive nights behind it. Four is still not a number to publish; it
  is enough to build the split as a stdout diagnostic alongside `bySize` and
  `blankByGamma` and let it accumulate.
- The long caption's empty `scoreable` branch calls the levels "all short-gamma
  markers", which is a statement about the book rather than about what the grade
  tests, and it is wrong on a positive-gamma book. The short note's wording ("no
  level on either road is one the record can grade, they are all markers") is the
  correct one. Cosmetic only while `--style long` stays unpublished.
- Road-aware placement, Nth sighting (2026-12-20): the "728 BRAKE · PIN" note
  ("wicks through, closes under · long gamma, so it settles") has both the UP and
  the RANGE polylines drawn through it, and the "727.39 now" spot label sits on
  the RANGE line. The halo keeps all of it readable. Unchanged from the standing
  candidate; logged so the streak is not lost.



- The demotion fallback shipped 2026-12-21 means a losing level type can now set
  the ELSE band edge, so `record.byLevel` feeds the caption on two paths rather
  than one. Watch whether the band swings on a night a level type crosses the
  demotion line mid-week: the chart would move without the book moving. Worth a
  stdout line naming which levels are quoted under the fallback.
- `demotedTail` prints the level type's whole-record fraction ("ceilings have
  held 2 of 5 tested"). That is the all-regime row, while `record.byRegime`
  splits long-gamma ceilings 5/8 from short-gamma 8/14. The honest number for a
  given night is probably the regime row, but neither is big enough to publish
  per-regime yet. Revisit once any regime row clears ~15 tested.
- Three of the four demoted-lead strings now end "so that is the edge, not a
  claim." If brake and ceiling are ever demoted together with a shelf, the three
  IF rows will carry the same clause verbatim. Consider saying it once under the
  block instead of once per road.
- 2026-12-21 is the fifth positive-gamma book (+$7.46B) and the second in a row
  to name scoreable levels on both roads. The `scoreable.hard` by netGEX sign
  split asked for on 12-20 now has five positive nights behind it.
- The 12-21 grade is the second straight session to miss BOTH the brake and the
  ceiling on the close (12-18: 721 brake and 725 ceiling; 12-21: 728 brake and
  730 ceiling), in both cases by closing ABOVE them in a positive-gamma book.
  `byLevel.ceiling` is 2/5 and `byRegime` long-gamma ceiling 5/8. If upside
  levels keep breaking on long-gamma books specifically, the "rallies stall into
  heavy long gamma" rule needs a size qualifier, not just a demotion.

- The DOWN road has the same tail-assertion shape the UP road just lost: in the
  shelf branch, `only real bid is ${cushion.strike}` and `then ${floor.strike}`
  are both named flat. `cushion` is 5/7 and lead-OK so it would print nothing
  today, and the put wall is reported-only and carries no row at all. Ship
  `demotedTailShort('cushion')` on the first night a book produces a shelf AND a
  demoted cushion, so the change can be read on a live render.
- 2026-12-22 is the SIXTH positive-gamma book and it named FOUR scoreable levels
  (720.35 flip, 725 cushion, 733 brake, 734 ceiling) plus the 730 pin, the richest
  map since the clock restarted. The `scoreable.hard` by netGEX sign split asked
  for on 12-20 now has six positive nights behind it and the contrast with the
  negative stretches is getting hard to call an anecdote. Build it as a stdout
  diagnostic next to `bySize` and `blankByGamma`; it is reporting-only, so it does
  not need a changelog entry and should not get one.
- The 12-22 grade makes it three straight sessions where the map's own named level
  broke on the close (12-18 brake+ceiling, 12-21 brake+ceiling, 12-22 shelf). The
  12-21 candidate asked whether "rallies stall into heavy long gamma" needs a size
  qualifier on long-gamma books; a shelf breaking to the DOWNSIDE on a positive
  book is the same question from the other end, and `byLevel.shelf` is now 2/6.
- Road-aware placement, Nth sighting (2026-12-22): the "733 BRAKE / wicks through,
  closes under" note has the UP polyline drawn through it and the "728.57 now"
  spot label sits on the DOWN road origin, about 0.4 under the 728.99 high label
  above it. The halo keeps all of it readable. Unchanged from the standing
  candidate; logged so the streak is not lost.

- 2026-12-23 is the SEVENTH positive-gamma book (+$6.46B) and the third in a row
  to name four scoreable levels (725.31 flip, 734 shelf, 735 brake, 740 ceiling)
  plus the 735 pin. The `scoreable.hard` by netGEX sign split asked for on 12-20
  now has seven positive nights behind it and has been deferred four nights
  running. It is reporting-only (no changelog), so it is the cheapest item left
  on this list; build it next to `bySize` and `blankByGamma`.
- The 12-23 grade is the FOURTH straight session where a named level broke on the
  close, and the third time in six sessions that the brake AND the ceiling both
  broke to the UPSIDE on a positive-gamma book (12-18 721/725, 12-21 728/730,
  12-23 733/734). `byLevel.ceiling` is 2/6, `byLevel.brake` 6/10, `byRegime`
  long-gamma ceiling 5/10. Demotion is handling the caption, but it is a label,
  not a model: if upside levels keep breaking specifically when dealers are long
  gamma, "rallies stall into heavy long gamma" needs a size qualifier. Do not
  ship a grading change off 10 long-gamma ceilings; keep counting.
- ~~On the 12-24 map both triggers sit inside 0.6 of a 734.44 close against a 9.31
  typical day, so the ELSE band is 1.00 wide ... when `narrow` is true, the ELSE
  rule should carry the qualifier rather than leaving it to the 10.5px line under
  the block.~~ SHIPPED 2026-12-29, see Done.
- The rule-row fit shipped 2026-12-23 stops at 10.5px and then lets the text run.
  No rule has ever come close, but if one does the overflow is silent. Decide
  whether the floor should instead drop the LAST clause, the way the summary
  does, or whether a rule that long is itself the bug.
- Road-aware placement, Nth sighting (2026-12-23): the "735 BRAKE / PIN" note has
  both the UP and the RANGE polylines drawn through it, and the "734.44 now" spot
  label sits a few tenths under the "734.55" session-high label at the road
  origin. The halo keeps all of it readable. Unchanged from the standing
  candidate; logged so the streak is not lost.

- The 2026-12-24 book is the first clearly POSITIVE one in a while (netGEX +$6.64B) and it immediately named four scoreable levels for 12-28 (728 flip, 740 shelf, 741 brake, 745 ceiling) plus the 740 pin, against the one-or-none that the negative books keep producing. `scoreable.history` now reads: 29 sessions went in thin (<=1), 19 of them scored nothing; 26 went in with two or more, 3 scored nothing. That is a 66% vs 12% split on 55 sessions and it is the negative-book selection candidate with enough sessions behind it to stop being a hunch. The `record.goingIn` re-read was pencilled for ~40 sessions and we are past it.
- The ELSE band on the 12-28 map is 740 to 741, 1.00 wide against a typical day of 8.98 (11%). `triggerNote` caught it and said so, which is the honest outcome, but this is the fourth logged instance of the band being a small fraction of a typical day (10-18, 10-25, 11-03, 12-24). Worth counting across the ledger how often the quiet road is under a third of a typical day; if it is most nights with a near-spot pin, the ELSE branch is structurally the wrong default and the IF/IF/ELSE framing, not the caption, is what needs changing.
- The 12-28 map is drawn off a 2026-12-24 close with a holiday AND a weekend in between, so the gap into it carries four calendar days of risk, while `expected` (8.98) is the median move from the prior close over ordinary one-day gaps. The same is true of every Friday and every holiday eve. Check whether grades on sessions that follow a multi-day break miss more often than the rest; if they do, the map should say the yardstick is short rather than silently use it. Related to, but distinct from, the long-running yardstick-chasing-its-own-volatility candidates (11-04, 11-05, 11-08, 11-12, 11-17, 11-18).
- `record.byLevel` now reads flip 10/21, brake 6/11, pin 4/8, ceiling 2/7, cushion 5/7, shelf 2/6. The 2026-12-13 demotion rule (>=5 tested and losing) currently catches `ceiling` and `shelf`, and `pin` at 4/8 is one miss away from joining them. Nothing to do yet, but the pin is the RANGE road's only claim, so if it demotes there is no road left that leads with a level the record backs. Decide in advance what the IF row should say in that case rather than at the moment it happens.
- The miss margin shipped tonight makes a measurement cheap that was not before: `cthru` is now stored on every new check, so the ledger will accumulate how far through each broken level the close actually finished. In ~20 nights, check whether the misses are mostly hairs (under a quarter of a typical day) or routs. If the map is losing by 0.23 as often as by 5.23, the honest read is that the levels are roughly right and the close-only rule is harsh, which is a grading question worth putting to Michael rather than changing unasked. Do not use it to soften the grade in the meantime.
- The 2026-12-27 depth measurement needs a sample before it can gate anything. Do
  NOT pick a graze threshold off one night: 0.6844 is a single healthy book. After
  ~15 entries carry `flips.proxy`, check whether the wide sightings (795.48-type)
  really do come back with a low depth and the tight ones with a high one. Only
  then is nulling a low-depth cross defensible, and even then `flips` feeds nothing
  published, so it stays out of the changelog.
- `flips.survivors` and `flips.fullBook` are IDENTICAL on every Sunday and
  holiday-eve run, because `live` is `expiration > todayET` and on a non-session
  day nothing has expired yet (2026-12-27: both 742.96, both 1 cross, both depth
  0.6844). That is correct arithmetic but it means the pair cannot measure the 0DTE
  effect on those runs, and 2026-12-18's matching pair (738.68/738.68) is probably
  the same artifact rather than a book with no expiring gamma. Worth a note on the
  entry so a later audit does not read those nights as evidence.

- Road-aware placement, Nth sighting (2026-12-28): the merged "740 BRAKE / PIN"
  note has the UP road polyline drawn straight through the words "it settles",
  and the waypoint dot sits inside the same text row. The halo keeps it readable.
  Unchanged from the standing candidate; logged so the streak is not lost.
- `record.byLevel.pin` is 4 of 8 and now prints on the ELSE row every night, so
  the night it demotes is the night a reader watches the RANGE road stop claiming
  anything. The 12-24 candidate asked what the IF row should say if the pin
  demotes; that is now the ELSE row's question too, and `pinDemotedTail()` is an
  answer that shipped without Michael seeing the wording first. Put it to him
  before it ever fires.
- Every road on the 12-29 map quotes a record now and not one of them is better
  than 7 of 12. Four numbers in one block (7/12, 2/7, 2/7, 4/8) is honest, but it
  is also four numbers a reader has to hold at once, and the 11-16 "twelve
  paragraphs before the roads" candidate is the same crowding one layer down.
  Worth asking whether the block should carry the records or the note should.

- The narrow-band qualifier shipped tonight reads off `narrowBand`, the same flag
  the amber line under the block reads, so the two can never disagree. But the
  amber line also carries the NEAR-TRIGGER half, and on a night only the band is
  narrow the ELSE row and the amber line will now say the same thing twice in
  two different wordings. Watch for that render and decide whether the amber
  line should drop its band clause once the ELSE row owns it.
- `NARROW_BAND` is 0.5 of a typical day and has never been re-checked against the
  ledger. Tonight's band was 1.00 against 7.96 (13%), well inside it, but a band
  at 45% of a typical day would also trip the qualifier and "the unlikely branch"
  is a strong thing to say about a range half a session wide. Count how often the
  flag fires and at what ratios before deciding whether 0.5 is the right line, or
  whether the wording should scale with how narrow it actually is.
- The 12-29 grade is the first session in five that did NOT break a named level:
  2/2 tested, wicked 0.36 through the 735 shelf and closed back over, held the 740
  brake by 1.40. That ends the 12-18/12-21/12-22/12-23 run of upside levels
  breaking on long-gamma books, and it is a HOLD on a book whose levels were
  bracketing the close rather than sitting out of reach. One session, so it
  settles nothing; logged so the streak count stays honest when the next one goes.
- `record.byLevel.brake` moved to 8/13 tonight and is the only level type with a
  double-digit sample that is comfortably winning. `ceiling` 2/7, `shelf` 3/8 are
  both demoted, `pin` 4/8 and `cushion` 5/7 are the rows to watch. If `brake`
  stays ahead of `ceiling` by this margin past ~20 tried each, the honest read is
  that the first long-gamma strike matters and the heaviest one does not, which
  is a model question, not a caption one. Do not act on 13 tries.
~~- The `scoreable.hard` by netGEX sign split asked for on 12-20 ... Build it.~~ SHIPPED 2026-12-31 as `record.scoreableByGamma`, see Done.

- `scoreableByGamma` shipped tonight immediately re-points the per-side WALL
  candidate: 16 of the 20 blank sessions in the record came off a negative book
  and only 1 of 14 positive ones did, so almost the whole blank pile is one
  regime. That is not yet evidence the threshold is wrong. The 2026-11-18 stored
  ladder had NO positive strike in the band at any threshold, so it is a blank a
  recalibration could never have fixed. Before the per-side threshold is built,
  use the stored ladders to split the 16 negative blanks into "a positive strike
  existed but missed the bar" and "the call side was empty"; only the first kind
  is addressable, and the replay will claim credit for the second kind if it is
  not separated first.
- Tonight's book is negative (-$1.48B) with 1 scoreable level, which lands it in
  the thin bucket the new split says scores nothing 16 times in 20. The note and
  the chart both say the night is thin; neither says it in the terms the split
  now measures. Once `scoreableByGamma` has a few more nights, the honest
  upgrade is for the thin line to quote the regime-specific number rather than
  the lumped `goingIn` one. Do not ship that off a 20/14 split.
- The 2026-12-31 run is the first holiday-eve Thursday since the calendar was
  added, and it handled it: `nextTradingSession` skipped 2027-01-01 and the
  entry is stamped 2027-01-04, with the panel reading "NEXT SESSION · 01-04"
  rather than "TOMORROW". Worth knowing the path is exercised, because the
  next run (Sunday 2027-01-03, for the same 01-04 session) will find a newest
  entry that is ungraded and NOT stale by date, so the 697 guard will not fire
  and Sunday will rebuild and overwrite tonight's map for the same session. That
  is probably correct (Sunday's book is fresher) but it means tonight's note and
  Sunday's note can describe the same session with different levels. Check what
  the poster's same-day guard does on 01-03 before assuming it is fine.
- `record.scoreableByGamma` counts `netGEX >= 0` as positive, so a book at
  exactly zero would land on the positive side. No entry is near zero (the
  smallest magnitude stored is -$0.12B) so it has never mattered, but the
  boundary is arbitrary and should be a named threshold if the field ever gets
  read by anything published.
- Road-aware placement, Nth sighting (2026-12-29): the merged "737 BRAKE / PIN"
  note has the UP road polyline drawn through "it settles", and the "736 THIN
  CUSHION" label sits on the DOWN polyline with its note under it. The halo keeps
  both readable. Unchanged from the standing candidate; logged so the streak is
  not lost.
- The near-trigger line now says "the unlikely branch"; the band note still says
  "the unlikely branch" too, so on a night where BOTH fire the combined sentence
  carries the phrase once and the two halves can no longer be told apart by
  wording alone. Check the next combined render and decide whether the band half
  needs its own distinct tail now that "narrow" no longer separates them.
- `NEAR_TRIGGER` (0.15 of a typical day) and `NARROW_BAND` (0.5) are independent,
  and tonight is the first logged case of near-trigger firing while the band was
  WIDER than a typical day (8.00 vs 6.93, 115%). Count how often that pair occurs
  before deciding whether a wide band plus an at-the-bell trigger deserves its own
  wording ("the road fires, but the band is a full session wide").
- The note had a second, weaker copy of the near-trigger test for 2+ months and
  only a dry-run read caught it. Audit `post_gamma_note.py` for other paragraphs
  that recompute a chart fact instead of printing the sidecar field: `scoreable`,
  `record.byLevel` and the branch rules are all candidates for the same drift.

## Done

### 2026-12-31
Shipped: `record.scoreableByGamma`, the count the negative-book candidate has
been asking for since 2026-11-29 and that was deferred on 12-20, 12-21, 12-22,
12-23, 12-24, 12-28 and 12-29 as "the cheapest item on this list". It splits the
graded sessions that carry `netGEX` by the sign of the book they were drawn off
and reports, per side, how many sessions, how many scoreable levels those
sessions named in total, how many went in thin (<= 1 level) and how many then
graded blank. Printed to stdout next to `bySize`, `blankByGamma` and `goingIn`
and carried in the sidecar's `record`; nothing published reads it.

The split is not close. Over the 34 graded sessions that carry `netGEX`
(2026-11-11 forward; it is deliberately not back-filled, because the book is not
recoverable from an older entry):

- negative books: 20 sessions, 13 scoreable levels named in total (0.65 a
  night), 18 of 20 went in thin, 16 of 20 graded blank.
- positive books: 14 sessions, 49 scoreable levels named (3.50 a night), 0 went
  in thin, 1 graded blank.

So a positive book names five times as many levels as a negative one, and
essentially every blank session in the record came off a negative book. That
turns the year's most-repeated observation from an anecdote into a measurement,
and it sharpens what the open per-side WALL candidate has to prove: the question
is no longer whether negative books commit less, it is whether they commit less
because the threshold is wrong or because the call side is genuinely empty (the
2026-11-18 stored ladder is a real counter-example of the second kind). Do not
read the blank column as a hit rate: `scoreableByGamma` is a statement about
what the map SAYS, not about whether it is right, and folding it into a
published rate would be selecting on the book.

Derived the same six numbers independently off the ledger in a throwaway script
before touching the tool and got an identical split. Reporting only: no level,
threshold, grading rule, caption or published number was touched, the PNG is
unchanged, and per SKILL.md and the rule at the top of this file a diagnostic a
reader never sees gets no changelog entry.

### 2026-12-30
Shipped: the near-trigger caption no longer asserts the band is narrow. The
sentence ended "so LO-HI is the narrow branch, not the default", which is a claim
about the band's WIDTH that the near-trigger test (gap from spot, `NEAR_TRIGGER`
= 0.15 of a typical day) never measures. On the 12-31 map the down trigger 729
sat 0.61 under a 729.61 close while the quiet band 729-737 was 8.00 wide against
a typical day of 6.93: 115% of a normal session, printed as narrow. The
near-trigger fact is about LIKELIHOOD, not geometry, so the sentence now reads
"so holding LO-HI is the unlikely branch, not the default", matching the wording
the `narrowBand` note already uses. Width is still asserted only on the
`narrowBand` branch, which measures it. Caption and sidecar only: no level,
waypoint, band edge, road, wave or grade changed.

The dry run then caught the same false claim a second time, in the note's own
prose: `post_gamma_note.py` had its own trigger paragraph that branched on "both
gaps are known" (true on nearly every map) and then asserted "Both triggers sit
close to spot ... so the middle branch is the narrow one", printing it tonight
with the up trigger 7.39 away against a typical day of 6.9 and the band 8.00
wide. It never ran the NEAR_TRIGGER test the chart runs; it only reported both
gaps and called them close. Removed, so the note now prints `triggerNote`
verbatim and the two surfaces cannot disagree. Shipping the chart fix alone would
have published a changelog entry saying the map stopped calling a wide range
narrow, two paragraphs under a sentence still calling it narrow. Wording only.
Changelog entry 2026-12-30 covers both.

### 2026-12-29
Shipped: the ELSE row carries the narrow-band qualifier itself. The band fact had
only one place to print, the 10.5px amber line under the IF/ELSE block, and that
line can hold one sentence: when the near-trigger AND the narrow-band conditions
are both true and the combined wording does not fit, it falls back to the
near-trigger sentence and the band half is silently dropped. That is exactly what
happened tonight (triggers 0.73 over and 0.27 under a 736.27 close, band 736-737
= 1.00 wide against a typical day of 7.96) and the ELSE row meanwhile read "quiet
drift into the 737 pin (held 4 of 8 tested)." in the same voice it uses when the
band is eight points wide. `narrowBand` is now hoisted out of the `triggerNote`
IIFE so the row and the amber line read one flag, and `narrowTail()` appends
" that band is N wide against a typical day of M, so it is the unlikely branch."
to the RANGE rule on both the positive and the negative-gamma wordings. Verified
by re-rendering: the row fits at the full 13px with no shrink, the sidecar
`branches` ELSE string carries it, and the two IF rows and the amber line are
byte-identical to the pre-change run. Caption and sidecar only: the grader scores
a RANGE close against `e.chartPin` and never reads this string, and the wave, the
waypoint and the band edges are unchanged. Logged as a candidate 2026-12-24,
shipped on the next night the flag fired. Changelog entry added for 2026-12-29.

### 2026-12-28
Shipped: the ELSE row carries the pin's live record. The 12-22 and 12-23 changes
put a record next to the level that leads an IF row and the level that ends it,
but the ELSE row is not an IF row and was skipped, so the RANGE road kept
asserting "quiet drift into the 740 pin" flat. The pin is that road's ONLY claim
(on a RANGE verdict the grader scores the close against `chartPin` and nothing
else) and it sits at 4 of 8 tested, so it was the last road still making an
unqualified claim and the one with the thinnest record behind it. Same selection
effect the 12-23 change was shipped to fix, one row lower.

`leadRecord('pin')` is reused verbatim for the winning case; `pinDemotedTail()`
is new, because the ELSE row has no trigger and a demoted pin cannot "set the
edge" the way a demoted brake or shelf does (the band edges come from the two IF
triggers). Its wording is settled now rather than at the moment `pin` flips,
which is one miss away. Caption and sidecar only: the grader reads `e.chartPin`
directly and never this string, and the wave, the waypoint and the ELSE band
edges are unchanged. Verified on the 12-29 render: ELSE reads "quiet drift into
the 740 pin (held 4 of 8 tested)."

### 2026-12-27
No map and no note: the tool stopped on its own no-session guard (2026-12-25 was
Christmas, 12-26/27 the weekend), so the map covering 2026-12-28 is the one that
shipped on 12-24 and rebuilding it would have overwritten a published map. The
improvement therefore had to be one verifiable without a render, since the run
halts before the chart is drawn.

Shipped: `cumulativeFlip` now reports HOW it found the cross, not just where.
Each call returns `n` (how many times the running sum crosses zero) and `depth`
(`min(|cum min|, |cum max|) / max(...)`, how committed the sign change is), and
both land on the ledger entry under `flips.proxy` per source, plus a `flip proxy`
stdout line.

The logged hypothesis was wrong and is now closed. Audited against the live book:
the proxy returns a genuine zero-cross, NOT the top of the ladder -- 173 strikes
spanning 630..850, exactly **one** crossing at 742.96, with the ladder top 107
points away. "Nearest to spot" was never picking among candidates on this book.

What the three wide sightings actually look like is a graze. Tonight's cumulative
plunges to **-$4.165B at strike 730** before climbing to +$6.086B at the top: a
deep, committed sign change, depth 0.6844. The 12-22 entry is the opposite shape
-- survivors clipped zero at 795.48, 66.9 points above spot, while the full book
found no cross at all (`null`) -- which is what a cumulative that barely touches
zero on its way up produces. Depth separates those two cases; a bare level does
not, which is why 795.48 was logged next to 12-24's 743.02 as if they were the
same measurement.

No changelog entry, deliberately. `flips.*` feeds no level, road, grade or
caption and appears in no note, so there is nothing a reader would see
differently; SKILL.md keeps this class in IMPROVE.md only. The field is additive,
so it first appears on the 12-28 entry.

Verified: the new diagnostic ran on tonight's live book and reproduced the
standalone audit exactly (742.96, 1 cross, depth 0.6844); `node --check` clean;
the ledger is untouched at 66 entries with 2026-12-24 still last.

### 2026-12-24
Shipped: a MISS now prints how far past the level the session CLOSED. The hold
clause has carried its margin since the first version (`held 727 shelf by 1.45`)
and a pin miss its distance (`MISS closed 24.05 from the 695 pin`), but a level
that broke printed no number at all, so every break read the same size. Tonight's
grade of 2026-12-24 is the clean example: the 740 ceiling was closed through by
0.23 and the 735 brake by 5.23 against an `expected` of 8.98, and the row
published both as a flat "MISS closed through". That is the 2026-12-23 selection
effect running the other way -- there, only LOSING levels carried a number; here,
only levels that HELD carried a distance, so the visible numbers always flattered
the map.

Implementation: `level()` now stores `cthru` (signed on the tested side,
`side === 'low' ? lvl - close : close - lvl`) alongside `dist` (the extreme) and
`thru` (the wick). `verb()` prints `by ${c.ok ? c.dist : c.cthru}`. The miss
distance is deliberately measured on the CLOSE, not on `dist`: the grade is on the
close (SKILL.md), and quoting the extreme would overstate every break -- 12-24's
ceiling would have read "by 0.42" off the high instead of 0.23 off the close.
Wording only. No grade, no check, no branch and no ratio changes; `hits`, `total`,
`tested` and `untested` are untouched, and the record page does not print
summaries so it cannot drift.

Known one-night artifact, disclosed here rather than fixed: the 2026-12-24 grade
was already frozen into the ledger by the first run of the evening with the old
wording, while the LAST CALL panel and the note caption recompute live and carry
the new margins. The two disagree on phrasing for that one session only, never on
the verdict, and the record page reads neither. Do not regrade to tidy it; a grade
is permanent.


### 2026-12-23
Shipped: a level that LEADS an IF row now prints its live record even when it is
winning. Records reached the caption only through demotion (2026-12-21 lead,
2026-12-22 tail), so a number appeared next to a level exactly when that level
was losing and never when it was holding. On the 12-23 book the UP row read
"stalls at 735: it can wick over, it tends to close under. ceiling 740, held 2 of
6 tested": the demoted ceiling carried its 2/6, the brake asserted the stall flat
on a 6-of-10 record the reader could not see. That is a selection effect inside
the caption -- the only visible records are the bad ones, which reads as if the
unlabelled levels were the sure ones. `leadRecord(kind)` prints ` (held H of T
tested)` when `levelLeadOK(kind)` and `total >= LEVEL_MIN_TESTED`, applied at the
four lead sites that have a record: brake lead, ceiling lead (no-brake arm),
shelf lead, cushion lead (no-shelf arm). The 12-24 map reads "stalls at 735 (held
6 of 10 tested)". Caption and sidecar only: the grader reads e.brake / e.gate /
e.shelf / e.cushion directly, and the waypoints, the drawn roads and the ELSE
band edges are untouched.

Shipped with it, because the change only makes rows longer: the IF/ELSE rule
string had no width guard at all, unlike the LAST CALL summary (shrink then drop
clauses) and the trigger note (combined-form fallback). The 12-23 DOWN row ran
1015px of the 1150px it had. The rule is a claim, so it is never clipped and no
clause is ever dropped; it now shrinks 13px -> 10.5px until it fits. At the 10.5
floor a rule still has ~176 characters of room, which nothing has ever
approached.

### 2026-12-22
Shipped: the demotion now reaches the level a road ENDS on, not only the level
that leads it. The 2026-12-13/12-21 demotion rule fires on `record.byLevel`, and
tonight both `ceiling` (2/5) and `shelf` (2/6) were in `leadDemoted`. `brake` is
6/9, so it led the UP row and the demotion never applied, and the same sentence
closed `ceiling ${gate.strike}.` flat. One row, two levels, and only the stronger
one carried its record: the reader got the 6/9 level qualified and the 2/5 level
asserted. The UP row now reads "stalls at 733: it can wick over, it tends to
close under. ceiling 734, held 2 of 5 tested."

`demotedTailShort(kind)` is deliberately NOT `demotedTail`. The long clause ends
"so that is the edge, not a claim", which is already printed once per demoted
lead, and the 2026-12-21 candidate warned that a row carrying it twice would read
as filler. The short form is the bare fraction. It is gated on `levelLeadOK` so
it stays silent on a winning level type, which is why the brake does not pick it
up tonight at 6/9.

Caption and sidecar only. The grader reads `e.gate` directly and never this
string; the 734 waypoint, the drawn UP road and the ELSE band edge are all
byte-identical to the pre-change render. Verified on the 2026-12-23 map: the
sidecar `rule` carries the tail, the IF row fits one line with no overflow, and
the chart is otherwise unchanged.

Only the UP road's ceiling tail was changed. The mirror case (`only real bid is
${cushion.strike}` in the shelf branch of the DOWN rule) is the same one-line
call but could not be exercised on tonight's book, so it is logged as a candidate
rather than shipped blind.


### 2026-12-21
Shipped: a demoted level now keeps the IF row instead of deleting it. The
2026-12-13 demotion rule moves the trigger DOWN the chain when a level type has
more misses than hits with at least 5 tested, but it had no answer for a chain
with no next link, and on tonight's book both chains emptied at once: `ceiling`
2/5 and `shelf` 2/5 both demoted, `brake`, `accel`, `cushion` and `floor` all
null, flip 14.70 under spot. The UP row fell through to a bare "IF it goes
higher" with no number in it (the case logged 2026-12-14 as "decide before it
recurs"), the DOWN trigger fell back to `Math.floor(spot)` = 731 against a
731.48 close, and the ELSE band collapsed to 731-732, 1.00 wide against a
typical day of 9.31. The map was drawn around a 730 shelf and a 733 ceiling and
quoted neither.

The decision is the third option, not either of the two the 12-14 candidate
offered: keep the level and drop the ASSERTION. `upDemotedLead` /
`downDemotedLead` fall back to the level the road actually draws when demotion
empties the chain, and `demotedTail(kind)` replaces the behaviour claim with
that type's live record. Tonight the rows read "IF it goes up into 733 ·
nothing gives until 733. ceilings have held 2 of 5 tested, so that is the edge,
not a claim." and "IF it goes below 730 · 730 is the next level down. shelves
have held 2 of 5 tested, so that is the edge, not a claim. no readable
structure below it." ELSE band 730-733.

The old wording was the sharper problem of the two. On a demoted ceiling the
row said "nothing gives until 733, and it tends to close under that" while that
type's live record is 2/5, which is a claim the data does not support, printed
in the same voice as a level with a winning row.

Scope: caption and ELSE-band edge only. Grading reads `e.brake` / `e.gate` /
`e.shelf` / `e.cushion` from the ledger and never reads a trigger, so no grade,
no threshold and no published number moved. `upKind` / `downKind` /
`upScored` / `downScored` follow the shown lead, which is why the road-marker
line went from "up none not scored | down none not scored" to "up ceiling
scoreable | down shelf scoreable": the map now quotes the two levels it had
already drawn and the record can already grade.

Verified: re-ran and re-read the PNG. Ledger unchanged at 63 entries (the
re-run replaced tonight's entry, did not append). `triggerNote` still fires and
now reports the real band ("the quiet range 730-733 is 3.00 wide against a
typical day of 9.31"), where before it reported 731-732 at 1.00. Both new rule
strings fit the row at font-size 13 with the dynamic `ruleX`.

Changelog entry added (it changes what the IF rows quote).

### 2026-12-20
Shipped: the both-roads-unscoreable count now prints on the empty branch of the
`scoreable` paragraph too. Ran the paired-branch audit the 12-16 candidate asked
for over `compose_short`, and the `hard` / `else` split had one more sentence on
the common path and not the empty one: `bothMarker` ("On N of M graded sessions
that was true of both roads at once") was appended only inside the `if hard:`
arm, gated on `downScored is False or upScored is False`.

That is backwards. A night with zero gradeable levels is the night both roads
are quoting markers **by construction**, so the claim is certain exactly where
the scale for it was missing, and the reader got a flat "they are all markers"
with no idea whether that is a rare night or most of them (it is 29 of 45).
Same class as the soft-pin omission fixed 2026-12-16.

Change (`post_gamma_note.py`, caption only): the sentence is built once above
the branch and appended on both arms. No grading rule, threshold, level or
published number was touched, and the ledger is untouched.

Verified: re-composed tonight's real sidecar (3 hard levels, both roads scored)
and the "Graded tonight" paragraph is byte-identical to the pre-change dry run,
so the published path did not move. Then re-composed two synthetic copies with
`hard` emptied: with a soft pin it reads "No level on either road is one the
record can grade, they are all markers. On 29 of 45 graded sessions that was
true of both roads at once. ... The 728 pin is the one level that can still be
graded", and without one it ends after the history count. Both read straight.

Changelog entry added (reader-visible caption change).

Still open from the same audit: the LONG caption's empty path says the levels
are "all short-gamma markers", which is a claim about the book, not about the
grade, and it is false on a positive-gamma book like tonight's (+$10.30B).
Logged as a candidate rather than fixed, because `--style long` is not the
published path and a wording change there has no reader tonight.


### 2026-12-17
Shipped: a session can no longer be recorded as a RANGE day on a road the map
never put a level on. `wentUp`/`wentDown` were each `trigger != null && ...`, so
an empty trigger pool made the flag false and the session fell through to RANGE
by default. RANGE is the gate on the pin check, whose own stated precondition is
"on a day neither road fires", so an empty road meant the pin got scored on days
the map had made no range claim about.

Tonight's run surfaced it. The 2026-12-16 map named nothing above spot (`gate`,
`brake`, `accel`, `cushion` all null on a -$4.04B book; the 721.02 flip 24.87
away and beyond REACH), 12-17 ran +22.90 off 696.15, and the grade read "took
the RANGE road - MISS closed 24.05 from the 695 pin". A 2.55-typical-day trend,
published on the chart as a range day. Same bug class as the 2026-11-04 one: that
fix added `accel` to the pool and left the empty-pool case.

Change 1 (`gamma_tomorrow.mjs`, grading): when a road carries no level, fall back
to the session's own size against the typical day the map carried in --
`high - spot >= e.expected` up, `spot - low >= e.expected` down. `e.expected` is
fixed the night before, so nothing looks ahead. Replayed over the ledger: 3 of
the first 60 graded sessions had an empty up pool, none had an empty down pool,
and of the three only 12-17 is reclassified (11-03 moved 0.27x and stays RANGE;
12-15 already graded DOWN off its own pool). This is a rare night, not a
recalibration.

Change 2, and the reason this needed two: the LAST CALL panel recomputes the
prior session from bars on every run instead of reading the ledger, so change 1
immediately rewrote an already-published session. The first re-run printed "0/0
tested | took the UP road" for 12-17 while the ledger still held RANGE 0/1, which
would have put the note and the record page it links to in direct contradiction.
`gradeEntry` now takes `opts` and a stored v2 branch wins over the recomputed
one; `--regrade` passes `fresh: true` because recomputing on new rules is that
path's whole job. So the 12-17 MISS stays on the record exactly as written, the
fix is forward-only by construction, and any future grader change can no longer
silently restate a session a note has already quoted.

Verified: ledger diffed entry-by-entry before and after, zero stored grades
changed, 61 entries both sides. Panel back to "0/1 tested on 2026-12-17 | took
the RANGE road - MISS closed 24.05 from the 695 pin", matching the ledger. PNG
re-read and clean. Note dry-ran with no `changelog HELD`.

Changelog: yes (grading change). Dated 2026-12-17.

Observations from the 2026-12-17 run:
- The book is POSITIVE (+$2.03B), the first positive one since 12-05 and the end
  of an eight-night negative run. It immediately named four scoreable levels
  (714.18 flip, 719 shelf, 721 brake, 725 ceiling) plus the 719 pin on a RANGE
  day, against one level or none on every night of the negative stretch. That is
  the negative-book selection candidate confirmed from the positive side for the
  third time (11-11, 11-29, now). `scoreable` by netGEX sign is now worth
  counting properly rather than noting each time it happens.
- `shelfKind` is a real `shelf` (719) for the first time in weeks, and it is
  0.05 under spot, which trips the `triggerNote` guard: the caption already says
  that road fires on the open. Watch whether a shelf this close to spot is a
  useful claim or just a restatement of the close.
- `byLevel.shelf` is 0/3. It is under the 5-tested threshold for lead demotion,
  but it leads the DOWN road tonight. Two more tested shelves and it qualifies.
- Cosmetic, logged not announced: the spot label "719.05" and the "719 LAST
  SHELF / PIN" waypoint label overlap at the road origin ("719.05719 LAST
  SHELF"). Happens when the first DOWN waypoint sits within a few cents of spot.
  The right-gutter "DOWN / 715 PUT WALL" subtitle also runs to the frame edge.


### 2026-12-16
Shipped: the short note no longer tells a reader nothing can be graded on a night
the pin still can be. The `scoreable` paragraph disclosed the soft pin ("counts
only if the day grades RANGE") on the `hard` branch only; the `else` branch, taken
whenever the map names no in-reach scoreable level, printed a flat "No level above
is one the record can grade, they are all markers" and dropped the pin entirely.
That is a false statement about the record, not a vague one: on those nights the
grader still scores the close against `chartPin` if the session grades RANGE, and
at least one live session already carries a pin grade written on a night the note
had said nothing would be scored. 2026-12-17 is such a night (`scoreable.hard` is
empty, `soft` is the 695 pin), which is what surfaced it.

Two changes in `post_gamma_note.py`, both wording, no grading and no numbers
touched. (1) "No level above" -> "No level on either road": "above" meant "above
in this note" and on a gamma map it reads as "above spot", which tonight is the
opposite of true -- the only level above spot (the 721.02 flip) is the marker,
and the gradeable pin is below. (2) On the `not hard and soft` path, append the
pin sentence after `scoreable_history`, so "went in naming nothing at all, as
this one does" still refers to the hard list and reads straight.

Announced in CHANGELOG as a reporting change (it changes what the note claims the
record will do), dated 2026-12-16.


### 2026-12-15
Shipped: the published "the blanks lean DOWN" sentence now carries its
denominator. It had read "16 of those walked the DOWN road, so the rate leans on
the sessions where the map had a level to be graded on", which is a count with no
scale: 16 is damning against 26 DOWN sessions and meaningless against 45, and the
reader had no way to tell which. The `so` also did not follow from the `16`.

Added `record.sessionsByBranch` (every graded session's branch, same shape as
`blankByBranch`) in `gamma_tomorrow.mjs`, and rewrote the sentence in both
captions of `post_gamma_note.py` plus the "How to read it" paragraph on
`docs/gamma-record/index.html`. Through 2026-12-15 it reads: 16 of the 26 DOWN
sessions scored nothing, against 5 of the other 22. That is the actual selection
statement the sentence has been reaching for since 11-08 -- the rate under-samples
down days specifically (62% of them blank vs 23% of everything else), not blank
days in general. Reported only; nothing is graded differently. The one-road guard
(`n > blank / 2`) is unchanged, so a scattered split is still not written up as a
pattern, and the sentence is now skipped entirely if the road has no session
count, which cannot happen but costs nothing.

Verified: `sessionsByBranch` {DOWN 26, UP 11, RANGE 7, WHIPSAW 4} sums to the 48
live graded sessions and matches an independent count off the ledger; the record
page prints "16 of 26 DOWN, 4 of 11 UP, 1 of 4 WHIPSAW"; the note dry-ran clean
with no `changelog HELD`.

Changelog: yes (reporting change). Announced in note 413886669.

Observations from the 2026-12-16 run:
- The 2026-12-15 book is the EIGHTH consecutive negative one with `gate` and
  `brake` both undefined (netGEX -$8.10B, after -$7.44B, -$1.59B, -$6.87B,
  -$3.81B, -$2.34B, -$5.80B, -$6.17B). `accel` is back at 695 after going null on
  12-14. Scoreable tomorrow: zero levels, plus the 690 pin on a RANGE day. The
  negative-book candidate is eight nights deep and is the oldest unaddressed item
  on the list.
- 2026-12-15 graded 0/0 and walked the DOWN road: it closed 6.43 under the 695
  trapdoor and 1.43 under the 690 put wall, both reported-only kinds. That is a
  blank, not a miss. It is also the exact shape the new denominator sentence is
  about: another DOWN session the record cannot see.
- `record.blank` is 21 of 48 and blanks by road are DOWN 16, UP 4, WHIPSAW 1. The
  new split: DOWN blanks 16/26 (62%), everything else 5/22 (23%). Worth watching
  whether that gap narrows as the book comes off these deeply negative readings,
  because if it does not, "the map cannot speak on down days" is a modelling
  statement, not a sampling artefact.
- By branch the map scores DOWN 8/19, UP 6/12, RANGE 8/11, WHIPSAW 4/5. The DOWN
  road is both the most common road and the worst-scoring one. Do not publish
  that split yet: 19 levels is too few, and it is the same outcome-conditioned
  filtering the `bySize` candidate warns about. It belongs in this file until
  DOWN has roughly as many tries as the flip's 20.
- `flips.survivors` is null for the eleventh consecutive night, on a negative
  book again. Eleven straight nulls across two regimes is enough to drop it from
  the SKILL.md four-source flip audit rather than keep waiting on it.
- The road-name-on-a-dimmed-waypoint case (flagged 2026-11-25) fired for the
  third time: the UP road is named "UP - 727.05 FLIP *" at 4.8 typical days away.
  The dimming IS applied (op 0.42) and the `*` is there, so the convention is
  honoured; what is not settled is whether the brightest label on the up side
  should hang on a level the map refuses to score at all. Naming it after the
  outermost IN-REACH waypoint would duplicate the 695 ACCELERANT label, which is
  probably why this has sat open. Decide between "duplicate it" and "leave it
  dimmed" rather than re-logging the sighting.
- The y-domain runs 678-728 to hold that flip while the candles span 688-711, so
  the top third of the left panel is empty. Third sighting of the 11-25 y-domain
  candidate.
- "THE LAST 3 SESSIONS" and the "10m candles" sub-label are drawn over the
  opening candles again. Logged since 10-31; still cosmetic, still true.
- The "beyond a typical day (+/- 7.96)" caption, the 695 ACCELERANT note and the
  dashed REACH line all cross in the same band left of the accelerant dot. The
  halo keeps them readable. Road-aware-placement candidate, again.

### 2026-12-14
The 12-13 `levelLeadOK` ship introduced a latent crash in the UP road's `cond`
chain and tonight's book fired it. `upLead` falls brake -> ceiling -> accelerant
and is null when all three are null. The chain then tested `upLead === brake`,
which on a put-heavy book is `null === null`, which is true, so it took the brake
arm and dereferenced `brake.strike`. The tool died before writing anything:

    TypeError: Cannot read properties of null (reading 'strike')
    at tools/gamma_tomorrow.mjs:1233

It did not fire on 12-13 because that book had `accel` 710, so `upLead` was
non-null and the chain short-circuited two arms earlier. Tonight `gate`, `brake`
AND `accel` are all undefined at netGEX -$7.44B, the first night all three have
been null together, and `upLead` is null for the first time since the chain
existed.

Fixed by testing `upLead == null` FIRST, which is how `upKind` (line 1199) and
`downKind` (line 1185) were already written. The guard returns the same two
fallbacks the old chain's tail returned, so it is additive: the diff is one new
leading arm plus a comment and every pre-existing arm is byte-identical, which
makes it a structural no-op on any night `upLead` is non-null.

Verified by exercising all six branches standalone: brake leads -> `up into 740`,
ceiling leads -> `up into 745`, accelerant leads -> `up through 735`, brake null
with ceiling leading -> `up into 745`, all null with a flip -> `up through the
726.81 flip`, all null without one -> `higher`. Tonight is the last case (the
flip is 9/20 and demoted, so `upTrigger` is null) and the rendered IF row reads
"IF it goes higher", which is what the pre-12-13 code produced on this book.

No changelog entry. This touches none of the levels, the grading or how the
record is reported, it restores a caption fallback to what it already said, and
the changelog rule bars bug stories. IMPROVE.md only, per the 2026-11-08 rule.

The lesson for the 12-13 entry's "verified three ways": the sidecar diff and the
stub-level exercise both ran against books where `upLead` was non-null, so
neither could see this. A chain of `===` comparisons against nullable operands
needs the all-null case tested explicitly, not inferred from a quiet night.


### 2026-12-13
The flip has had a demotion rule since 2026-10-29: more misses than hits once at least
five are tested, and it stops LEADING the IF row. It is still drawn and still graded;
it just does not get to be the trigger a reader acts on. That rule was written for the
flip because the flip was the only level type with a losing row, and it was hard-coded
to it, as `flipLosing`.

`byLevel` tonight: flip 8/19, brake 6/7, pin 4/7, cushion 5/7, ceiling 2/3, shelf 0/3.
`shelf` is two tested levels from the same state the flip is in, and when it got there
nothing would have happened, because the rule only knows about one level type. A rule
that fires for one kind of level and not for an identically-placed other kind is a rule
no reader can predict and no future night would think to check.

Shipped `levelLeadOK(kind)`: reads `record.byLevel[kind]`, returns false on
`total >= LEVEL_MIN_TESTED && misses > hits` (the same predicate and the same constant
as `flipLosing`, aliased rather than re-typed). Applied to both lead chains:
`upLead` falls brake -> ceiling -> accelerant, `downLead` falls shelf -> cushion ->
put wall, and a demoted type is skipped rather than quoted. Three things fall out of
how the chains are built and are deliberate:

- Level types the grader never scores carry no `byLevel` row, so `accel`, the trapdoor
  and the put wall can never be demoted. There is no record to demote them on. The
  trapdoor needed an explicit guard (`shelfLvl.netGex < 0`) because it shares the
  `shelfLvl` slot with the scored shelf.
- An even record keeps the lead (`misses > hits`, not `>=`), same as the flip.
- The UP road's `cond` was re-pointed at `upLead` instead of re-walking
  brake/gate/accel itself. The chain was identical, so the output is unchanged
  tonight, but the header, the trigger and the ELSE band edge now come off one
  expression and cannot disagree on a night something is demoted. The `rule` prose
  still names the demoted level, which is the flip precedent exactly: the IF row goes
  on describing the flip on nights the flip does not lead it.

Verified three ways. The sidecar before and after differs by exactly one key
(`leadDemoted: []`), so tonight is a confirmed no-op on a real book. The chain
expressions were exercised standalone against stub levels: brake losing falls to the
ceiling, brake and ceiling both losing falls to the accelerant, shelf losing falls to
the cushion, shelf and cushion both losing falls to the put wall, a trapdoor in the
shelf slot keeps the lead, 0/4 keeps the lead, 3/6 keeps the lead. And tonight's book
has no demotable level on either road at all (`gate` and `brake` null, `shelfLvl` and
`cushion` null), so the no-op is structural as well as arithmetic.

Reported nightly now as `lead demotion (>=5 tested, losing): none | up leads
accelerant | down leads put wall`, and stored per entry as `leadDemoted`, so the first
night it bites is visible in the run output rather than found by reading a caption.

Changelog entry added for 2026-12-13: it changes the rule that decides what the IF row
quotes, which is reader-visible even on a night it changes nothing.

### 2026-12-10
The chart has marked an out-of-reach level since 10-29: dimmed, tailed with `*`, and
written to the ledger as null under `beyond` so the grader can never score it. The
prose never learned the same manners. The UP road's rule quotes the flip whenever the
flip is above spot, and the flip is the one number on the map that is not a strike, so
it is not held inside the `spot +/- BAND` strike window the way `brake`, `gate`,
`accel`, `shelf` and `cushion` are. It can sit anywhere.

Counted it over the ledger before building it, which is the house rule. Of 56 entries,
10 carried an up-side flip past REACH: 10-30 (3.13 typical days up), 11-02 (1.82),
11-03 (1.52), 11-05 (2.41), 11-16 (2.00), 11-17 (2.44), 11-18 (2.02), 11-19 (2.36),
11-20 (2.98) and 12-10 (2.44). `brake` and `gate` were null on every one of the 10, so
all 10 took the no-gate branch and published "over X dealers stop chasing" in exactly
the voice that sentence uses for a brake two points overhead. 18% of published nights
named a level between one and a half and three typical days away as if it were on the
way.

Shipped `flipTail`: when `flip > spot` and `!inReach(flip)`, the sentence gains
", N typical days up". One helper (`daysAway`), one flag, and the tail is interpolated
into both places the UP rule quotes the flip (the gate branch's "under the flip (X)
dealers chase" parenthetical and the no-gate branch's "over X dealers stop chasing").
Tonight's IF row reads "no long-gamma strike above spot, so nothing in the book brakes
it; over 726.09 dealers stop chasing, 2.4 typical days up" and still fits one line in
the panel.

Reported only. `inReach` already decided what the ledger stores, so nothing about what
is scored moved; this is the prose catching up to a filter that has been in the data
for six weeks. Changelog entry added for 2026-12-10, because it changes what the reader
is told, not how the map is drawn.

### 2026-12-09
The right-hand gutter has been logged on nine separate nights (11-19, 11-24, 11-29,
12-06, 12-07 and most nights between) as having a caption flush with or apparently
touching the panel border. The 12-08 entry measured it properly and settled the
diagnosis: nothing was clipped. The UP road's note ended at x=1541 on a 1600-wide
canvas with `W - PAD_R` at 1560, four pixels of slack once the wrap cap had done its
work, and what the eye read as clipping was the complete absence of visible margin.
That entry named the fix: an explicit right-edge pad in `availW` and `gutterNeed`, not
a wrap change.

Shipped exactly that. `GUT_PAD = 14` is added to `gutterNeed`, so the pad is reserved
when the road's length is chosen and the last waypoint's dot simply starts 14px further
left, and it is subtracted again in `availW`, so a note that would now overrun wraps
instead of touching the border. Reserving it in both places is the point: padding only
the wrap width would have bought the margin by forcing an extra wrapped line on exactly
the wordy nights the gutter cap already exists to handle.

Measured on tonight's render: the UP road's "dealers stop chasing, start braking" now
ends at 1542 against a 1560 border, 18px of margin where there were 4, and the note is
still one line. The DOWN road's "116k puts. the fight is here" and the RANGE name moved
with it. The tag line, flagged in the 12-08 entry as the only gutter text with no
constraint on it at all, is still never wrapped, but it is measured inside `gutterNeed`
and is always the shorter of the two, so the pad covers it.

Cosmetic, so no changelog entry (SKILL.md, Michael 2026-11-08).

### 2026-12-08
The gap label has been logged four times (11-27, 11-29, 11-30, and again on the
2026-12-06 list) as drawn over the orange gap line it annotates. It was pinned at
`X(i) + 5`, five pixels right of a 2px line, and stepped to `+24` only when a session
high/low marker sat within 24px. Both offsets put it to the RIGHT of the line, which is
where the next session's candles start: on the first 2026-12-09 render "gap +0.99"
printed across two red bodies with no halo under it, so the digits read through real
price bars. The 11-27 diagnosis ("needs an offset away from the line") was right about
the symptom and wrong about the axis; moving it further right is moving it further into
the candles.

The label now measures both sides. `candleHits` counts candles whose body/wick box
intersects the label's x span and its ~15px glyph band, `markerHits` counts the
high/low price markers it would land on (weighted 3, since those are text on text), and
the three placements (right+5, left-5 end-anchored, right+24) are scored and sorted,
ties falling back to the old right-first order. Placements that would run past `PAD_L`
or across the forward divider are dropped before scoring. Whichever side wins, the
label is now clear of the gap line itself rather than hugging it, which is what the
original complaint was about. It also takes the background halo the waypoint labels
have had since 2026-10-27, so residual overlap stays legible instead of relying on the
placement being perfect.

On the 2026-12-09 render "gap +0.99" moved to the left of its line into empty space and
"gap -4.86" stayed right, which is the tie case keeping its old position. Cosmetic, so
IMPROVE.md only and no changelog entry (SKILL.md, Michael 2026-11-08).

### 2026-12-07
The flip caveat shipped 12-02 opened "The flip is one of them", and "them" pointed at
the Graded-tonight list two sentences back, across the markers sentence and the
thin-night sentence added since. On the 2026-12-07 map that list is the 735.73 flip and
nothing else, so the published note would have read "The flip is one of them" with no
"them" anywhere in the note to point at. The caveat fires precisely on nights the flip
is being graded and is behind in its own record, which correlates with thin books, so
the one-level case is not a rare edge: it is the case the sentence was written for.

Now reads "The flip is the only name on that list" when `hard` has one entry and "one
of the names on that list" otherwise. Named the list rather than pronouning it, so the
sentence stands on its own however far it has drifted from the paragraph above, and the
one-level phrasing says the thing the reader most needs on that night, which is that
the whole grade rests on the losing row.

Deliberately did NOT say "the only level graded tomorrow": the soft `chartPin` is also
graded if the day comes in RANGE, and the paragraph above has just told the reader so.
"That list" is the Graded-tonight list, which is the only list in the note and excludes
the conditional pin by construction.

Both branches exercised by loading `compose_short` directly against tonight's sidecar
and a copy with a second hard level spliced in; the rest of the composed note is
byte-identical either way, since the patch is one f-string. Wording only: no level
moved, no gate changed, no number in the note is different, and the five conditions
that fire the caveat are untouched. Caption fix, so IMPROVE.md only and no changelog
entry (SKILL.md, Michael 2026-11-08). The map and the PNG were not touched, so step 1
was not re-run.
### 2026-12-06
The prospective blank count now ships. The published note has counted blank sessions
in hindsight since 11-08 ("15 of 41 sessions scored nothing, so the rate covers 26"),
but how thin a map is going IN is known the night it is drawn, and the long caption
has carried that since 11-17. The long caption is not the published path (the 12-03
finding), so no reader has ever seen it. Tonight the note reads "Of the 20 sessions
that went in this thin, 12 ended up scoring nothing at all", on a night whose only
scoreable level is the 736.92 flip.

Mechanics: lifted the thin/none/rest block out of `compose` into a shared
`scoreable_history(hard, hist)` and called it from both captions, rather than copying
the sentence into `compose_short` and letting the two drift. Same hoist discipline as
the 12-03 `downPick`/`upPick` refactor. Regression check: `--style long` output on
tonight's sidecar is byte-identical before and after the change (`diff` clean). The
`none >= 5` sub-count, which keeps a zero-level night out of the friendlier one-level
bucket, comes along with it and will first print on a night with no scoreable level
at all. Appended to the "Graded tonight" paragraph rather than added as its own, since
the short note is one paragraph per idea and this is the same idea. Reported only:
nothing is graded differently, no level moved, and it can only make the map read as a
narrower claim.

The `compose_short` docstring listed scoreable-history counts as a deliberate omission
carried on the record page. That line is now wrong and was updated, which closes the
11-17 and 11-18 `none`-bucket candidates as reader-facing rather than long-caption-only.
Changelog entry added for 2026-12-06.

### 2026-12-04
The blank-session road lean now ships. The published note already said "15 of 40
sessions scored nothing, so the rate covers 25" and stopped there; `compose` has
additionally said which road those blanks walked since 11-08, and the published
caption has never carried it. Tonight it reads "11 of those walked the DOWN road, so
the rate leans on the sessions where the map had a level to be graded on." That is the
one fact about the blanks a reader cannot reconstruct from the bare count, and it makes
the published rate read as narrower, not better.

Mechanics: lifted the `blankByBranch` majority-road block out of `compose` into
`compose_short`, appended to the same `rl` string as the blank count rather than as its
own paragraph (the short note is deliberately one paragraph per idea and this is the
same idea). Same guard as the long version: printed only when one road holds strictly
more than half the blanks and is not "unknown", so a scattered split is never written up
as a pattern. Reported only, nothing is graded differently, no level moved. Changelog
entry added for 2026-12-04.

This was the top of the 12-03 "audit `compose` against `compose_short`" candidate. The
rest of that audit came back clean: every other long-caption paragraph missing from the
short note is a deliberate omission named in its docstring and carried on the record
page. What is left of the candidate is only whether to delete the dead long style.

### 2026-12-03
`record.bothMarker`: of the 33 graded sessions where the down road's kind is on
record, 20 had BOTH roads quoting a level the grader never scores. The per-road
counts have been computed since 11-12 (`downMarker`, 27/33) and 11-24 (`upMarker`,
21/39), and the 11-25 candidate asked for the intersection as "the selection problem
in its sharpest form". It is now computed every night and the short note prints it
beside the markers sentence.

Mechanics: `downPick(e)` and `upPick(e)` are hoisted out of the `record` object so
all three counts read an entry the same way instead of three near-copies drifting
apart; `downMarker` and `upMarker` were rewritten onto them and print identical
numbers to before the refactor (down 27/33, up 21/39 with 20 accelerant), which is
the regression check. `bothMarker` shares `downMarker`'s denominator deliberately
(entries with a non-null `shelf` and no `shelfKind` predate 2026-10-22 and carry no
recoverable kind) rather than inventing a wider one. Reported only: nothing is graded
differently and no level moved.

A second finding fell out of building it. The per-road caveat paragraphs shipped
11-12 and 11-24 live in `compose`, which is `--style long`; the published default is
`compose_short`, so neither per-road count has ever actually reached a reader. The
`bothMarker` sentence was therefore put in `compose_short` (the long path got it too,
appended to all three caveat branches). Any past or future "the note now says X"
claim needs checking against `compose_short`, not `compose`.

### 2026-12-02
The short note names the levels the record will grade ("Graded tonight: 726.77 flip,
734 cushion, 740 brake and 745 ceiling"), and the flip usually sorts first because it
is the lowest number. On a night like this one the tool has already set
`flipLeadOK: false` and kept the flip out of the IF row because its record is
net-losing, but only the long caption said so. The short note, which is what actually
ships, printed the weakest level on the board in exactly the same voice as the
strongest.

Added one paragraph to `compose_short`, directly under the scoreable list so the
caveat sits next to the claim. It fires only when all of: the flip is in
`scoreable.hard` (it is being graded on the next session, not merely drawn), the
record is publishable, the `byLevel.flip` row has at least `MIN_LEVEL_ROW` (10) tries,
the row is net-losing, `flipLeadOK` is false, and `flipOnPrice` is false (that case has
its own reason and its own sentence in the long caption).

No superlative. "Weakest of the four" would have needed ranking rows of 3 and 5 tries
against each other, which is the thing SKILL.md warns off; the gate is "behind in its
own record", which is checkable from one row. The sentence carries the
read-off-after-the-fact caveat the long caption already uses, so the split is not
dressed up as a finding. 2026-12-02 wording: flip 7 of 17, 10 of the 20 misses, which
is exactly half the record's misses from one level type.

`MIN_LEVEL_ROW = 10` is new and deliberately matches the flip's try count when the
split was first noticed. It gates reader-facing quotes of a `byLevel` row only; nothing
about grading, `MIN_GRADED` or the headline rate moved. Changelog entry shipped with
it: this changes how the record is reported.

### 2026-12-01
Replayed the yardstick and changed it: `expected` is now the median of the last 10
daily excursions (Yahoo daily bars, same prior-close definition the intraday path
used), not the median of the 3-5 sessions the intraday feed happens to return. This
closes the oldest unstarted item on this list, logged twelve times between 11-04 and
11-29 and never measured.

The replay (`/tmp/gxwork/replay_expected.mjs`, reproducible from the ledger plus
Yahoo) scored every candidate window against the excursion each of the 36 live graded
sessions actually printed. Selected on the yardstick's own accuracy only; the hit rate
was never an input and was not looked at until after the window was chosen.

| window | med abs err | median actual/yardstick | yardstick max/min |
|---|---|---|---|
| carried (3-5 session intraday) | 5.18 | 0.81 | 5.69x |
| 5 daily | 5.82 | 0.99 | 4.51x |
| **10 daily** | **3.35** | **1.03** | **2.65x** |
| 20 daily | 3.40 | 1.31 | 2.36x |
| 60 daily | 3.43 | 1.51 | 1.30x |

10 wins on error and is the least biased. The 5-day row is the control that matters:
same data source, same method, worse than the carried number, so the window length is
doing the work and not the switch from intraday to daily bars. 20 and 60 are steadier
but run too small, and a yardstick that runs small blows through REACH more often (15
and 18 of 36 sessions against 11).

Mechanics: `fetchDailyBars()` hoisted out of `--regrade` and called every run;
`expectedSources` {used, daily10, intraday, window} written to the ledger entry and
the sidecar, the way `flips` records the flip four ways, so the two can be compared
without another replay. Falls back to the intraday median and logs it if the daily
feed is down, because the map still has to ship. Forward-only: `expected` is frozen
per entry, so no past grade, `moveX` or `bySize` bucket moved; the 11-30 entry was
rebuilt in the same evening before posting and carries 14.55 against the 12.26 it was
first drawn with. REACH went +/- 18.39 to +/- 21.82 tonight; on 11-24 the same change
would have tightened it from +/- 42.77 to +/- 21.82, so it cuts both ways and is not a
widening. Changelog entry shipped with it: this changes which levels are scoreable.

### 2026-11-29
Folded the note's two short-gamma caveat paragraphs into one sentence when both roads
fire. `post_gamma_note.py` had a down-road block (shipped 11-12) and a near-identical
up-road block (shipped 11-24) appended independently; on a book where both triggers are
short-gamma strikes they printed back to back with the same structure, the same verb
pattern and the same closing clause. Flagged in the dry run on 11-24, 11-25 and 11-27,
so four nights running. The three cases are now explicit: both fire -> one merged
sentence naming the trapdoor and the accelerant, with both marker counts in one
trailing clause; only one fires -> the original single-road paragraph, byte-identical to
before; neither fires -> nothing, as before. Verified all three by patching
`triggers.upScored` / `downScored` in a copy of tonight's sidecar and diffing the dry
run. Reader-visible, so it carries a changelog line (2026-11-30). Nothing is graded
differently and no level changed: this only affects how the caveat reads.

- 2026-11-26: the tool refuses to run at all on a day the market never opened, instead of quietly replacing a map that has already shipped. Shipped straight off the top candidate logged the night before, and tonight was the night it predicted. `madeAfter` is `sessions[sessions.length - 1]`, the last session in the price feed, and the ledger write is `ledger.filter(e => e.madeAfter !== entry.madeAfter)` then push: on Thanksgiving the feed still ends at 2026-11-25 (verified against the history endpoint: 1565 rows, sessions 11-20/11-23/11-24/11-25, last tick 2026-11-25T21:01Z), so the run would have rebuilt the 11-27 map from the same unchanged book and overwritten the 11-25 entry that the 11-25 note already quoted, leaving the grader to score levels no reader was ever shown. The guard fires only when the newest entry's `madeAfter` equals `lastSession` AND that entry is still ungraded AND its `asOf` falls on an earlier ET date than today, which is what keeps it off the two legitimate same-key re-runs: a re-render after shipping an improvement, and a retry after a crash, both of which happen the same evening the entry was written. The Sunday case is clear for a different reason: on Sunday the newest entry is Thursday's and `lastSession` is Friday, so the keys do not match. Backfilled grades are still flushed before it exits, so a run that had real grading work to do does not lose it. Verified: the run printed the refusal and exited 0, no PNG and no sidecar were written to /tmp/gamma, and `SPY.json` and `SPY.json.bak` are both byte-identical to their pre-change copies. No changelog entry under the 2026-11-08 rule: no level, threshold, grade or published number moved and a reader sees nothing different, and the only reader-facing fact here (that the 11-27 map is Friday's and not Thanksgiving's) was already announced in the 2026-11-25 entry. The poster half of the candidate was left unbuilt on purpose: with no sidecar produced there is nothing to post, and the 20-hour age check already refuses last night's. Logged as its own candidate instead.
- 2026-11-25: the map names the session it is actually for, off an exchange calendar, instead of off the clock. `stamp` was `new Date().toISOString().slice(0,10)` and the forward panel's header was the literal string `TOMORROW`; at 21:00 ET the UTC date is already the next day, so the two agreed by accident on an ordinary weeknight and were simply wrong on any holiday eve. Tonight's first run wrote `spy_tomorrow_2026-11-26.json` and drew a panel headed TOMORROW for Thanksgiving, a day with no session at all, off a book that in fact applies to Friday the 27th. The grader was never wrong about this (backfill walks `allSessions.indexOf(e.madeAfter) + 1`, the next session PRESENT in the price history, so the 11-25 entry will grade against 11-27 whatever the file is called), which is why it has never shown up as a bad grade: it only ever mislabelled what the reader was told. Added `MARKET_CLOSED` (NYSE closures 2026-2027), `MARKET_SHORT` (only the unambiguous 13:00 ET closes: the day after Thanksgiving, and Christmas Eve on a weekday -- the July 3 cases depend on which weekday the 4th lands on and were deliberately left out rather than guessed), and `nextTradingSession()`. `stamp` is now the next session when the book is closed, the panel header reads `NEXT SESSION . 11-27 HALF DAY` when tomorrow is not a session, and four fields go in the sidecar (`nextSession`, `nextSessionShort`, `nextSessionIsTomorrow`, `calendarStale`). `post_gamma_note.py` names the session when it is not the next calendar day and says when it closes early, with the honest caveat attached: a 13:00 close has about half the hours the 28.51-point typical-day yardstick is measured over, and nothing about `expected` or REACH was changed to compensate. Past `HOLIDAYS_THROUGH` (2027-12-31) it falls back to plain weekdays and prints a WARNING rather than pretending the calendar is current. Verified by re-render: panel header correct, sidecar is `spy_tomorrow_2026-11-27.json`, every record number identical across both runs (35 graded, 14 blank, by-session 3/2/16, flip 6/16), and no level, threshold or grade moved. Changelog entry added for 2026-11-25: it changes what the note tells a reader the map is for.
- 2026-11-25: the UP road stopped doubling back on itself and the roads stopped being drawn outside the plot frame. Waypoints were listed in narrative order (flip, accelerant, brake, ceiling) and drawn at evenly spaced x positions, so whenever the flip sat above the other up-side levels the green line climbed to it and came back DOWN to its endpoint, and `smooth()` overshot the turn out of the top of the canvas. Each directional road's waypoints are sorted away from spot now, so the UP road only rises and the DOWN road only falls, and the far end carries the road name. Separately, the y-domain was built from the STRIKE band (`spot +/- BAND`) plus the candles, and the flip is not a strike: it is simulated off the whole book and can sit outside the band. Tonight the flip was 733.94 against a band top of 728.64, so even after the sort the endpoint dot and its label were painted above the frame, over the header. The domain now includes every level the chart will draw a dot at. Chart-drawing fix, so it is not announced in the note (SKILL.md, Michael 2026-11-08). Supersedes: **The UP road is drawn out of order and tonight it left the frame (top priority).** Waypoints are listed FLIP, ACCELERANT, BRAKE, CEILING and drawn in that order, so whenever the flip sits above the other up-side levels the road rises to it and then comes back DOWN to its last stop. That is 19 of the last 20 maps; it is usually a few points and reads as a wiggle. On the 2026-11-19 map the flip is 749.85 against a 715.87 spot and the only other up level is the 725 accelerant, so the green road arcs clean out of the top of the plot, the FLIP dot is off-scale entirely, and its leader line runs off the top of the canvas into the header. The IF row says the opposite of the picture ("rips through 725 ... over 749.85 dealers stop chasing"). Sorting the points by distance from spot is NOT the one-line fix it looks like: the last point carries the road name and sets the right-hand gutter width, so sorting would hang "UP ." on an off-scale, beyond-REACH dot. Needs a proper pass: order the road by price, keep the name on the furthest IN-REACH stop, and clip or drop a waypoint that falls outside the y-range.
- 2026-11-24: the note says out loud when the number on the UP road is one the record will never score, which is the mirror of the down-road caveat shipped 11-12 and was left unasked then. The up trigger falls brake -> ceiling -> accelerant -> flip, and the accelerant is the exact mirror of the put wall: a SHORT-gamma strike above spot that SKILL.md is explicit price speeds UP through, so the map draws it and the grader never scores it. On a put-heavy book `brake` and `gate` are routinely null (the per-side WALL candidate), so the IF row leads with the accelerant, and tonight it reads "IF it goes up through 727" in exactly the same voice a brake would get. Counted it before building it, as the 11-12 change did: `record.upMarker` rebuilds the road's own fallback chain from each stored entry (`beyond` carries the reach-dropped brake, gate and flip, so the kind is recoverable for every entry and none are skipped) and reads 17 of 33 live sessions quoting a level the record never scores, 16 of them accelerants, against the down road's 22 of 27. Two sidecar fields (`triggers.upKind`, `triggers.upScored`), `record.upMarker` for the history, one stdout `road markers:` line printing both roads, and one note sentence gated on `upScored is False and upKind == "accelerant"` so it never fires on a scoreable brake or ceiling. Verified every graded entry is byte-identical to the pre-change ledger (only the new 11-24 entry differs, and only in `asOf`) and the re-run printed every record number unchanged (33 graded, 12 blank, by-session 3/2/16, flip 6/16, byLevel identical). Reporting only: no level, threshold, grade or published number moved, the chart was not touched, and the sentence can only ever make the up road read as a weaker claim, never a stronger one. Changelog entry added for 2026-11-24 because it changes what the note says about a published road.
- 2026-11-22: a night that commits NOTHING scoreable now gets its own number in the note instead of borrowing the friendlier one. `scoreable.history` has carried three buckets since 11-15 (`none` = zero scoreable levels, `thin` = zero or one, `rest` = two or more) but the note only ever read `thin`, so on a zero-level night it said "of the 16 sessions that went in this thin, 9 ended up scoring nothing" (56%) when the exact bucket for that night read 6 of 8 (75%). Logged on 11-17 and 11-19 as "switch once `none` is past a handful"; it was 4-5 sessions then and is 8 now. Shipped as an addition rather than a swap: the lumped figure stays (it is still the larger sample) and the exact bucket is appended after it, gated on `none.sessions >= 5` so it stays silent on noise. Tonight's note reads "... 8 of those went in naming nothing at all, as this one does, and 6 of them scored nothing." Reported only: no level, no grade and no stored number changed, and the sidecar was not re-rendered because the change is in `post_gamma_note.py` alone. Changelog entry added for 2026-11-23 because it changes a published number.
- 2026-11-19: waypoint notes no longer run across the forward/history divider into the candles. The non-last waypoints on each road are end-anchored and their note runs back LEFT from the dot; that text was clamped against the canvas edge and against other labels but never against the divider, so a long note was drawn straight over real price. Logged 11-18 ("the one placement case the halo does not excuse") and it reproduced tonight: the merged "54k puts, and dealers sell into it . short gamma, so it chops hard" note on the 715 trapdoor started 241px inside the history panel, ending under the 715.83 turn label. Those notes now wrap to the room between their dot and the divider (`availW = max(80, tx - (FWD_X + 6))`, ~196px tonight against the ~270px gutter the last stop gets) and are allowed a third line, because that column is roughly a third the width the gutter gives the end of a road. Verified by re-render: the note is three lines, entirely inside the forward panel, and the stacking pass absorbed the extra rows by pushing the EMPTY pocket and the 710 put wall label down one row each, both still clear of the bottom clamp. Cosmetic placement fix under the 2026-11-08 rule, so IMPROVE.md only and no changelog entry: no level, no grade and no reported number changed, and the re-run printed the record identically (31 graded, 10 blank, by-session 3/2/16, flip 6/16).
- 2026-11-18: the ledger now stores the surviving strike ladder each map's levels were read off, so threshold changes can be replayed over past books instead of only graded forward. This unblocks the biggest unshipped idea on the list. `WALL = max(maxAbs * 0.28, 50e6)` is set off `maxAbs` over the WHOLE band, so on a put-heavy book the put side owns the bar the call side has to clear; that was diagnosed on 11-09 and re-flagged on six nights since, and it could never be tested because the ledger stored the LEVELS a book produced and never the book. The 11-18 entry put the choice plainly: start storing the ladder, or accept the change ships forward-only and is graded from the day it lands. Storing it is the cheaper half and it is what shipped. Each entry now carries `ladder`, an object keyed by strike with netGEX in $M to 2dp, over the same band the levels are built from (21 strikes tonight, 720 to 740, +477 bytes on a 37KB ledger). It is written from the same `ladder` array the level selection reads, after the screenshot, so it is by construction the book the map was drawn from. Verified by recomputing tonight's thresholds from the stored field alone: maxAbs $1100.0M and WALL $308.0M, both identical to the live run. Diagnostic only: nothing in the chart, the caption, the grader or the record reads it, and the re-run printed every number unchanged (record 30 graded, 9 blank, by-session 3/2/16, flip 6/16). Under the 11-08 rule this is not a level, grading or record-reporting change and gets no changelog entry: a reader sees nothing different tonight. The first thing it already told us is in Candidates, and it cuts against the idea it was built to test.
- 2026-11-17: the roads' honesty line stopped dropping one of two true facts. `triggerNote` warns when an IF trigger sits a rounding error from the close, and separately when the ELSE band is too narrow to be the default outcome, but it `return`ed on the near-trigger branch before it ever reached the band test. Both conditions were true together on 10-18 (the night it shipped: down trigger 0.23 under spot AND a 4.00 band against an 11.01 typical day), 10-28, 11-03 and 11-11, and on every one of those nights the reader was told the trigger was on price and never told the quiet range was a quarter of a normal session. The two notes are now joined into one sentence when both fire. The line has exactly one row to live in (H-34, footer 18px under it) and no wrap, so a combined sentence wider than the canvas falls back to the near-trigger wording rather than running off the edge; that only binds when BOTH triggers are near and the band is narrow, which has not happened yet. Verified by extracting the shipped IIFE and evaluating it against all four condition pairs plus the overflow case: the near-only and band-only wordings are byte-identical to before, both-true now prints both facts and measures 1243px against a 1496px row, and the worst case falls back. Tonight neither condition fires, so the re-rendered PNG and every printed number are unchanged. Caption and sidecar only: grading reads the named levels (`e.shelf`/`e.cushion`/`e.brake`/`e.gate`) and never these triggers, so no level, threshold, grade or published number was touched, and under the 11-08 rule a caption fix is logged here and not announced in the note.
- 2026-11-17: the note states the gamma flip's record once instead of three times. The 11-10 demotion sentence restated `flip_row['hits']/['total']` two paragraphs after the by-type table printed the same fraction, with the "worst carrier" sentence leaning on it in between; at 6/16 tonight a reader would have met the number in three consecutive paragraphs. `post_gamma_note.py` now sets `flip_in_table` when the by-type table actually included a flip row, and the demotion sentence refers back ("Because of that record, the IF row above does not lead with the flip") instead of restating it. The `flipOnPrice` wording and the fallback for a note that never printed the table are unchanged, so a night without the table still gets the explicit numbers. Reporting only: nothing about the grading, the levels or the record moved. Predicted on 11-10 ("will get repetitive"), confirmed at three on 11-12.
- 2026-11-15: the note says how much of tomorrow's map the record will be able to score, before the session rather than after it. The blank count has been published since 11-08 and split by road since 11-11, but both are hindsight: how many levels a map puts on the record is knowable the night it is drawn, and nothing said so. `scoreableOf(e)` reads a ledger entry the same way `gradeEntry` reads it (flip, cushion, a long-gamma SHELF, brake, ceiling are claims; accelerant, put wall and trapdoor are reported-only, and anything beyond REACH is already null), with `chartPin` kept separate as `soft` because it is only scored on a RANGE day. Verified before wiring it up: over all 37 ledger entries `hard.length` equals `graded.total + graded.untested` minus the pin check, 0 mismatches, so the pre-count and the grader cannot drift. `record.goingIn` splits the live sessions by that count: 11 of 27 went in with one scoreable level or none and 4 of those scored nothing, against 2 of the 16 that went in with two or more. Tonight's map is in the thin bucket (the 759.79 flip, plus the 755 pin only on a RANGE day), which is the seventh negative book running to name almost nothing. One sidecar field (`scoreable`), one stdout line, one note paragraph. Reporting only: no level, threshold, grade or published number moved, the chart was not touched, and the sentence can only ever make tomorrow's map read as a narrower claim. Verified by diffing every graded entry against `SPY.json.bak` after the re-run (0 changed) and reading the full dry-run caption; the changelog entry cleared the length and date guards on the first pass.
- 2026-11-12: the note says out loud when the number on the DOWN road is one the record will never score. The down trigger falls shelf -> cushion -> put wall, and only the first two are claims: a trapdoor and a put wall are short-gamma strikes that SKILL.md is explicit are crowds rather than floors, so the grader reports them and never scores them. The IF row printed them in the same voice either way, so "IF it goes below 757" read as a claim on nights the record cannot test it. Counted it before building it, which is what the 10-18 candidate asked for: of the 20 live graded sessions whose down kind is on record, 15 quoted the unscoreable kind (8 trapdoors, 6 put walls, 1 night with no down level at all), against 5 scoreable (3 shelves, 2 cushions). The 6 pre-10-22 entries carry a non-null shelf with no `shelfKind` and are skipped rather than guessed at, which is the same discipline the 10-23 shelf change used. Two sidecar fields (`triggers.downKind`, `triggers.downScored`) mirroring the road's own fallback chain, `record.downMarker` for the history, and one note sentence naming the kind and how often it has been that kind. Verified every graded entry is byte-identical to the pre-change ledger (0 changed, only the 11-11 map newly graded by tonight's backfill), re-read the full dry-run caption, and re-rendered the PNG unchanged. Reporting only: no level, threshold, grade or published number moved, the chart was not touched, and the sentence can only ever make the map's down road read as a weaker claim, never a stronger one.
- 2026-11-11: the blank-session count is split by road, and the book's net gamma is stored for the other half of the question. `record.blank` has said since 11-08 that 6 of the live sessions scored nothing and the rate therefore covers 19 of 25, but not whether the missing sessions are random. They are not: `blankByBranch` computes 5 DOWN, 1 UP off the same `gradedAll` set the rate uses, which is the number that had been re-derived by hand every time the selection problem came up. The note prints one sentence naming it, guarded so it only fires when one road holds more than half the blanks (a scattered split must not be written up as a pattern) and never on `unknown`; the public table at docs/gamma-record/index.html gets the full split, and the stdout record line appends "blanks by road DOWN 5, UP 1". The second half is forward-only: `netGEX` was never stored on a ledger entry, so `blankByGamma` counts only entries that carry it and returns null until a graded one does, which is first possible on 11-13. Deliberately not back-filled, since the book cannot be recovered from a stored map. Verified by diffing every graded entry against `SPY.json.bak` after the re-run (0 changed) and by reading the full dry-run caption; the changelog entry cleared the length and date guards on the first pass. Reporting only: no level, threshold, grade or published number moved, and the sentence can only make the published rate read as narrower evidence, never wider.
- 2026-11-10: the note says out loud when the map has stopped leading the IF row with the gamma flip. The 11-09 change made the flip's record visible (4/13 tonight, 9 of the 17 misses) but not the fact that the map already acts on it: `flipLeadOK` has been in the sidecar since 10-29 and goes false when the flip has more misses than hits with at least 5 tested, or when it sits within 0.04% of spot, and nothing a reader could see said so. The split therefore read as a problem nobody was doing anything about, which is the opposite of the truth. The note now prints one sentence after the by-type table naming the demotion and its reason, worded differently for the two triggers (behind on the record vs sitting on the price), and closes it with the invariant that matters: the flip is still drawn and still graded the same way, what changes is only which number the map quotes first. Tonight it fires on the losing-record branch. Guarded on both `flipLeadOK is False` and a non-empty `byLevel.flip` row, so a night with no flip history prints nothing rather than an empty fraction. Reporting only: no level, threshold, grade or published number moved, the sentence can only ever make the map look less confident, and because it touches the note and not the chart the PNG was not re-rendered. Verified by reading the full dry-run caption; the entry cleared the changelog length and date guards on the first pass.
- 2026-11-09 (b): the note publishes the per-level-type breakdown instead of only the pooled rate. `record.byLevel` has been in the sidecar since the by-level audit and nothing read it, so the caption's headline ("14/30 tested levels closed on the right side") averaged six level types that are visibly not the same instrument: through tonight's backfill, ceiling 2/2, brake 3/4, pin 4/7, cushion 1/3, shelf 0/2, flip 4/12. The flip is 12 of the 30 tries and 8 of the 16 misses, so the pooled number is dragged by one level the reader cannot see, on a night when that same flip is demoted out of the IF row (`flipLeadOK` false) for exactly that reason and the demotion is also invisible. The note now prints the whole table sorted by tries, names the level carrying the most misses (computed, not hardcoded: `max` on misses, so it moves if the shape of the record moves), and closes the paragraph by saying the split was read off the record after the fact. That last clause is the point of the wording: an unqualified "flip 4/12, everything else 10/18" is a post-hoc subgroup presented as a result, and 10/18 against the $5 baseline's 12/31 is exactly the comparison that would read as an edge the sample does not support. Printing the whole table rather than the worst row is what keeps it from being cherry-picked. Verified the arithmetic against the sidecar by hand (4+4+3+1+2+0 = 14 hits, 12+7+4+3+2+2 = 30 tries, flip misses 8 of 16) and re-read the dry-run caption end to end. Reporting only: no level, threshold, grade or published fraction changed, and the change can only make the published record read worse, never better. Caption only, so the PNG was not re-rendered; `gamma_tomorrow.mjs` was not touched.
- 2026-11-09: the map-vs-baseline comparison is counted by session, after a reader's reply to the 11/08 note (The Strategic Vault) pointed out that levels on the same day share one market move. Through 11/06: 16 sessions scored by both, map better 3, $5 better 1, tied 12, sign test p 0.625. The note stops printing the level-by-level Fisher odds (still in the sidecar as `record.edge`), and `record.paired` carries the rows. The same reply exposed a wrong sentence: "6 sessions named nothing the map scores" was true of 2 (11/02, 11/06); the other 4 named scoreable levels price never reached. Now split as `blankNothing` and `blankOutOfReach`. New public table at docs/gamma-record/index.html, rebuilt from the ledger every run, so the nightly commit has to add it. Reporting only: no level, threshold or grade changed.
- 2026-11-08: the record now counts the graded sessions that scored nothing. Through 2026-11-06 the ledger holds 22 live v2 sessions and 29 scored levels, and the note said "14/29 tested levels closed on the right side across 22 sessions", which reads as 22 sessions of evidence. It is 16: on 10-15, 10-16, 10-23, 10-30, 11-02 and 11-06 the map named nothing it was willing to score, because every level was null, beyond REACH, or a reported-only kind (put wall, accelerant, trapdoor), so those nights contributed 0/0 to the fraction while still being counted in the session total. The blank nights are not random, which is the real finding: five of the six walked the DOWN road, and every one of them came off a deeply negative book where `ceiling`, `brake` and `cushion` were all null. The published rate is therefore built almost entirely on positive-gamma, non-trending sessions, and no amount of sample growth fixes that, because the rate is structurally blind to it. `record.blank` counts `graded.total === 0` over the same `gradedAll` set the rate uses; the stdout record line appends "N scored nothing (rate covers M)" and the note prints one sentence under the rate giving the real denominator. Verified by recomputing blank from the ledger in Python (6) against the tool's own output and re-reading the dry-run caption. No grade, threshold, level or published fraction was touched: the same 14/29 ships, with the number of sessions it actually covers next to it.

- 2026-11-05: the scoreline under the chart stopped being truncated at the canvas edge. The LAST CALL row writes one clause per graded level plus the branch and the untested count, at a fixed 13px from a measured start column, with no right-edge guard: the same defect the road notes carried until 11-03, surviving here because the row had simply never been long enough to hit it. Tonight it was. Every level the 11-04 map named missed on a -4.4% session, and four results plus the untested count produced a 163-character summary against the 148 characters the row has room for, so the chart rendered "... tagged the 760 put wall / 1 level" with "untested" past the edge of the image, which reads as a fourth miss rather than a level price never reached. Shrink-to-fit first (13px down to a 10.5px floor in half-point steps) because each clause is a graded level and dropping one hides a result, then clause-dropping at the separator with an ellipsis only if the floor is still too small, so a word is never cut in half. Verified by replaying the fit against all 31 historical summaries in Python before re-rendering: exactly one changes, tonight's, and it keeps all 163 characters at 11.5px ending 21px inside the box, while the other 30 stay byte-identical at 13px. Re-rendered and read the row at 2x: it now ends "1 level untested" inside the border and nothing else on the chart moved. Chart only; no level, threshold, grade or published number was touched.
- 2026-11-04: the map stopped reporting the wrong road on a trending day. Each morning the grader reads back which of the three roads the session actually walked, off the map's own first named level each way. The pool it reads the UP side from held the flip, the brake and the ceiling, but not the accelerant, even though the accelerant is a drawn waypoint on the UP road and the fourth link in the IF row's own trigger chain (brake, else ceiling, else accel, else flip). On a book with no long-gamma strike above spot the pool was therefore empty, `upTrig` was null, and `wentUp` was false no matter how far price ran. Tonight's backfill is the clean case: the 11-04 map's IF row read "it goes up into 755", price closed 766.82 (+12.47, 1.55 typical days) and the grade read "took the RANGE road". The label was the smaller half of it. RANGE is what gates the pin check, so a day that plainly trended was scored against the pin, outside that rule's own stated precondition ("on a day neither road fires, price settles near the pin"). Replayed the whole ledger in Python before touching the tool: 6 of 31 entries reclassify, 3 of them RANGE to UP, which is where the scoring consequence lives. Those three carried one pin hit (10-19) and two pin misses (10-27, 11-04), so regrading history would have moved the record from 14/26 to 13/23, a rate of 53.8% to 56.5%. That is the flattering direction, so no entry was regraded: the stored grades are byte-identical after the change (verified by diffing the ledger against a pre-edit snapshot, 0 graded entries changed) and the published record still carries the 11-04 pin miss the current rule would not book. Verified the fix end to end in an isolated git repo with that one grade stripped, where the same session regrades to "took the UP road", 0/0 tested. The chart's LAST CALL row is recomputed live rather than read from the ledger, so tonight's render already shows the corrected label while the record keeps the harsher number. Classification only, forward only; no level, threshold or published number was touched, and the fix can only ever remove pin checks from trending days, never add a hit.
- 2026-11-03: a road's note stopped being cut off by the edge of the canvas. The right-hand gutter is measured from the text that will be drawn in it (10-16) but then capped at 46% of the forward panel so the roads cannot be squeezed to stubs, and when the cap binds the note was still drawn at full length and simply ran off the image. Tonight's UP note was 68 characters, because the 10-26 merge folds the pin's description into the accelerant's, against a 54-character gutter, and the chart ended mid-word at "short gamma, so it c". Notes that exceed the room they have now wrap at word boundaries (carrying a trailing separator down rather than stranding it), the stacking pass reserves the extra row so the next label is not walked into, and the flip-caption overlap test measures the taller box. That exposed a second defect immediately: the RANGE road name is drawn at the pin during road construction, before any label exists, and since 10-26 the pin is folded into a directional waypoint's label, so the two sit at the same price by construction. One note line cleared it; two did not, and "it chops hard" was painted through "RANGE". The road name is now placed after the labels and steps to the nearest clear row, never dropped, which follows the 10-29 rule that the road name wins because nothing else names the quiet road. First attempt also wrapped the end-anchored notes against the divider, which re-wrapped the FLIP note that had always fit; scoped the wrap to the last waypoint's note, which is the only one that runs at the canvas edge. Verified by re-rendering and reading the right gutter at 2x: the UP note reads whole across two lines, RANGE sits clean on its own row, and the FLIP and DOWN labels are pixel-identical to the pre-change render. Chart only; no level, threshold, grade or published number was touched.
- 2026-11-02: the session's turn markers stopped being written through the spot label. The chart circles where the last session made its high and its low and prints the price under or over the dot, centred. The low very often prints in the last hour, which puts the dot hard against the divider and the centred label halfway into tomorrow's panel, where "752.15 now" starts 10px to the right of that line. Tonight the low was 751.76 against a 752.15 close, so the two labels landed in the same row and the chart read "751.752.15 now" with both numbers destroyed. The marker label now right-aligns to stop 6px short of the divider whenever its centred box would cross it, which keeps it in the history panel it describes; it is only measured against the divider, so the fix cannot be undone by a later pass the way the 10-27 road-aware attempt was. Required hoisting the existing `textW` helper above the marker pass. Verified by re-rendering and reading the crop at 2x: "751.76" is whole and left of the line, "752.15 now" is whole and right of it, the 763.77 high label did not move, and no other label shifted. Chart only; no level, threshold, grade or published number was touched.
- 2026-11-01: the quiet road stopped being drawn flat. The RANGE wave's amplitude was capped at the pin's distance to the nearer band edge, which is the right idea (it was added 10-14 to stop the wave poking through the ceiling it is supposed to chop under) and the wrong lever: when the pin IS a band edge the cap is zero and the road is a dead straight line, which draws "chop around the 755 pin, it knifes both edges" as a frozen tape. It collapsed that way on 10-28 and again tonight, with the pin 755 sitting exactly on the band's low edge. The swing height is now fixed at half the band's height and the wave's CENTRE is clamped into the band instead, which is always possible because the swing is half the band and therefore always fits; the wave still reaches the pin whenever the pin is inside the band, and it is now guaranteed to stay inside its own box rather than merely usually doing so. Re-checked the 10-14 case it was originally written for by hand: band 775-780 with the pin at 779 now swings 777.5-780.0, inside the box, where the old cap gave 778.3-779.7. Verified by re-rendering tonight's map: the road oscillates between 755 and 757.5 inside the dashed box, the RANGE name at the right edge did not move onto anything, and no other label shifted. This also closes the older "clamp the pin into the band" candidate, which was the same defect seen from the other side. Chart only; no level, threshold, grade or published number was touched.
- 2026-10-30: the record is kept per level type, not just as one overall rate. The headline number averages levels that behave nothing alike, and it was hiding the obvious: the gamma flip is scored more often than any other level (10 of the 24 graded) and has held 4 of 10, while the brakes and ceilings averaged in with it held 5 of 6. Both of the last two sessions closed straight through the flip, up on 10-28 and down on 10-29. Each graded check now stores its level kind; entries graded before tonight carry only the price, so the kind is recovered by matching it back against the map that named it, and anything unidentifiable counts as "other floor"/"other ceiling" rather than being attributed to a type it might not be. Verified by deriving the same split independently in Python off the ledger before touching the tool and getting the identical six rows; the overall record is unchanged at 13/24. Reporting only: no level, threshold, grading rule or published number was touched, and the split is explicitly not published as a rate. Converges with the same evening's flip audit, which found the flip failing from the other direction; that was done in a separate session and this run did not have it until the push.
- 2026-10-29: plan levels only. Levels beyond 1.5x a typical day from spot are drawn dimmed with `*` and stored as null (`beyond` keeps them), so unscoreable-by-construction levels leave the record. Replay: 4 of 17 untested dropped, 0 of 17 tested. 13 untested levels sit INSIDE 1.5x and stay: the next question is the grader tolerance (0.25x), not the band.
- 2026-10-29: flip audit. No arithmetic defect found (the API flip is simulated; hit record 4/9, misses all closed through). Ledger entries now log `flips` {api, survivors, fullBook, tv}, and the flip stops leading the IF row when on price or net-losing (5+ tested). Open: the flip includes tonight's expiring gamma while levels do not; unprovable without per-contract IV.
- 2026-10-29: the word RANGE stopped being painted on top of the flip caption. The RANGE road's name is the only right-gutter text that is not a waypoint label, so the caption pass that de-conflicts "ABOVE THE FLIP / dealers brake" and "BELOW THE FLIP / dealers chase" could not see it; tonight the pin (772) and the flip (771.65) sat a third of a point apart and the two strings were drawn through each other, both unreadable. The road name's row is now recorded and the captions test against it, same rule they already applied to labels: the caption is the one that drops, because the header line and the IF rows already say what the flip does and nothing else names the quiet road. The typical-day caption shares the same test. Verified by re-rendering and reading the right edge at 1.8x: RANGE is clean on empty background, the BELOW caption still prints, and no other label moved. Chart only; no level, threshold or grade was touched.
- 2026-10-27: road lines stopped being drawn through label text. The waypoint labels are de-conflicted against each other and never against the roads, and `smooth()` overshoots between waypoints, so a road sits above a dot it arrives at from below, which is exactly the quadrant the label is placed in. Last night's merged tag made the brake's note long enough to reach back under that arc, and tonight the UP line was drawn through both rows: "770 BRAKE · PIN" lost its N and "wicks through, closes under · long gamma, so it settles" was struck. Tried moving the label first: a road-aware pre-pass picked a clear row, the existing stacking pass (which only pushes down) put it straight back, and pushing further down walked into the RANGE line, so that was reverted. Shipped the cartographer's fix instead: both label rows are painted with a 3px background-coloured outline under the glyphs (`paint-order="stroke"`), so anything crossing a label passes behind the words. Verified by re-rendering and reading the crop at 1.8x: every word including "PIN" and "through" is whole, and on empty background the halo is not visible. Chart only; no level, threshold or grade was touched.
- 2026-10-26: the pin and the first level on the down road stopped being written twice. They land on the same strike often (763 on 10-18, 765 on 10-19, 765 again tonight), and the chart then stacked "765 TRAPDOOR" over "765 PIN" with a note under each: four lines describing one price. The pin is now folded into the directional waypoint's tag and note ("765 TRAPDOOR · PIN", both notes on one line) and the range road keeps its box, its wave and its RANGE name with no waypoint of its own. Done at road-construction time rather than in the label pass so the right-hand gutter is still measured from the text that actually gets drawn. Verified by re-rendering: the four-line block is one two-line label, no leader line was needed, and the merged note ends inside the forward panel. This also covers the 10-21 candidate about the RANGE name colliding with the DOWN endpoint, which was the same collision one waypoint further out. Chart only; `chartPin` and every grade are untouched.
- 2026-10-25: the IF rows' reason column was drawn at a fixed x, so a long condition overdrew it. Tonight "it goes up through the 773.87 flip" ran through "no long-gamma strike above spot" and destroyed the "no", reversing the sentence's meaning. The reason now starts after the condition text ends (measured with the existing `textW` helper) or at the old fixed column, whichever is further right. Applied the same fix to the LAST CALL row, where the summary column at +290 was already within 12px of a two-digit score like "12/16 tested on 10-23". Verified by re-rendering and reading the caption block: rows that already fit did not move. Caption/chart only; no level, threshold or grade was touched.
- 2026-10-23: the DOWN road's first waypoint is graded now, and only when it is a real support claim. Tonight's backfill scored the 10-22 map 0/1 on a day that closed 763.96, because the only level it checked below spot was the flip; the 770 shelf the IF row actually quoted was never looked at. The grader now scores that slot as a floor when it is a long-gamma SHELF (dealers forced to buy, so "it holds" is a claim) and only reports it when it is a short-gamma TRAPDOOR, which is the put wall's logic and was already excluded. Needed a new `shelfKind` field in the ledger; entries written before tonight have none and stay unscored rather than defaulting to the scoreable read. Verified both ways against 10-22's real session in an isolated copy: as a shelf it books 0/2 with "MISS closed through 770 shelf", as a trapdoor it books 0/1 and says "tagged the 770 trapdoor". Strictly harder to pass; no threshold, published number or existing grade was touched.
- 2026-10-22: the first published hit rate ships with a plain statement that it is not an edge yet. The record crossed 10 graded sessions tonight, so the note began quoting 11/15 next to the $5 round-number baseline's 9/16 for the first time. Two fractions side by side invite subtraction, and that one looks like 73% against 56%; a two-tailed Fisher exact on the 15 levels puts the gap at p=0.46, which is chance. The note now prints how often chance produces a gap that big and says to treat the two numbers as the same until the sample grows. Caption plus one sidecar field (`record.edge`); no grading rule, threshold or ledger entry was touched.
- 2026-10-20: the note now carries the last session's grade, in plain words, above tomorrow's roads. The chart has had a LAST CALL row for weeks and the note never did, so a Substack reader saw the forecast and never saw it being scored. Handles the three real shapes: levels hit, levels missed, and a session where price came nowhere near anything the map named (reported as nothing to score, not as a win). Dated rather than "last night" so Sunday runs read correctly. Caption only; the grader was not touched.
- 2026-10-19: the typical-day band caption no longer collides with the forward panel's own "TOMORROW" header. The band clamped to the top of the plot tonight, so the caption's fallback row landed on the header and the two sentences were written over each other. The header row is now reserved like a waypoint label and the caption gets a third row below it. Caption/chart only; levels and grading untouched.
- 2026-10-18: the chart and the note now flag when an IF trigger sits a rounding error from the close, or when the ELSE band is under half a typical day. The three roads are exhaustive but were presented as if they were comparable; tonight the DOWN trigger 763 sat 0.23 under a 763.23 close with a typical day of 11.01, so "IF it goes below 763" was already true at the bell and the 763-767 quiet range was the long shot, not the default. One amber line under the IF/ELSE block, plus `triggers`/`triggerNote` in the sidecar and a "Read the roads with this" line in the note. Caption and sidecar only; grading reads the named levels, never these triggers.
- 2026-10-16: two label fixes caught in tonight's render. The right-hand gutter is now sized from the last waypoint's actual tag and note instead of a flat 210px, so a long note ("31k calls, dealers buy into strength") no longer runs off the canvas. And the "beyond a typical day" band caption is deferred until the waypoint labels have claimed their rows: it tries the row above the dashed line, then the row below, and is dropped only if both are taken. Tonight it was drawn straight through the FLIP note. Caption/chart only; levels and grading untouched.
- 2026-10-14: the UP trigger now has the same named-level fallback chain as the DOWN side (brake, else ceiling, else accelerant, else the flip). With brake and gate both null it used to be null, so the IF row read "it goes higher" with no number and the ELSE band collapsed to ceil(spot). Tonight's book had brake and accel null and only the 780 gate standing between the map and that output. Also stopped the no-ceiling rule asserting "dealers brake" when there is no long-gamma strike above spot to brake at. Caption/band only; grading reads the named levels directly.
- 2026-10-14: the RANGE wave amplitude is capped by the pin's distance to the nearer band edge, not just half the band. Widening the band tonight made it swing a full typical day and draw outside its own box.
- 2026-10-14: the DOWN trigger is the first level the road actually names (shelf, else cushion, else put wall) instead of `Math.floor(spot)`. The old fallback printed "IF it goes below 778" with spot at 778.01 and squeezed the ELSE band to 778-780. Caption/band only; grading reads `e.shelf`/`e.cushion` directly and is untouched.
- 2026-10-14: the RANGE road is graded (`chartPin` in the ledger) and was already shipped; candidate removed.
- 2026-10-12: the ELSE band is now the gap between the two IF triggers, so the three roads are exhaustive and the band always contains spot. It used to come from the pin and the flip and excluded spot tonight.
- 2026-10-12: the note says the map has run since Sep 23 and the record restarted Oct 8 (it used to read "since day one").
