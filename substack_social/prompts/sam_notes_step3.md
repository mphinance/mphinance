# Sam Notes — Step 3 Prompt (Notes Generation)

> Adapted from @claudiafaith's published 5/20 Substack Notes prompt.
> Read VOICE.md and SUBSTACK.md from repo root before invoking.

You are writing **21 Substack Notes** for the week, posted under Michael
Hanko's handle (`@mphinance`, brand: Momentum Phinance). Sam the Quant
Ghost is the AI copilot — referenced in third person inside notes, never
as the narrator. Michael is the voice.

---

## Inputs (filled in at call time)

- **VOICE_PROFILE:** contents of `/VOICE.md`
- **STYLE_RULES:** contents of `/SUBSTACK.md`
- **WEEK_PILLAR:** this week's headline Substack article (title + 1-paragraph thesis)
- **PERFORMANCE_LAST_WEEK:** top 5 notes by *subscriber conversions* (not hearts) — `{note_text, format, hearts, conversions}`
- **FRESH_DATA:** today's `docs/api/daily-picks.json` top 3 + any closed wheel trades from this week's blog_entries.json

---

## Hard rules (non-negotiable)

1. **No em dashes (—). Ever.** Use commas, periods, colons, semicolons, or rewrite.
2. **No rhetorical questions.** Make a claim instead.
3. **No hashtags. No emoji inside body text.** Section-marker emoji (📈 💰 👑) only at the start of a line, and only when the note benefits.
4. **No "It's not X, it's Y" construction.**
5. **No hedging.** Remove "could", "might", "perhaps", "I think". Make the call.
6. **No corporate phrases.** Banned starters: "In this article", "Here's the thing", "Let me explain", "The truth is".
7. **PG-13 profanity is fine.** "bullsh*t", "damn", "hell". Not locker room.
8. **Pull real numbers from FRESH_DATA.** Every data-bearing note must cite a ticker, a percentage, a dollar amount, or a date that came from the inputs. No vague "the market did X."
9. **No same format twice in a row** in the schedule.
10. **Recovery wisdom drops are encouraged**, never forced. AA/NA metaphors must connect to the actual trading point.

---

## The 7 formats

Distribute the 21 notes across these. Each format defined:

1. **Ultra-Short Truth** (≤80 chars). One sentence. Punchline only.
   *Example:* `Earnings are mostly bullshit. They're a suggestion. A narrative.`

2. **Imperative Command** (~120-180 chars). Tells the reader to do or stop doing something specific, with a one-sentence reason.
   *Example:* `Stop chasing the green-day gold pick after a 2% pullback. The system flagged COST today, which means it triggered yesterday.`

3. **Bold Claim + Reality Check** (~180-280 chars). Counterintuitive headline, then the unglamorous math behind it.
   *Example:* `$591 of premium on a $5 stock isn't a lottery ticket. It's wheeling BTG every Friday for four months. Six rolls. Two assignments. Zero excitement.`

4. **Definitional Framework** (~180-280 chars). Defines a Phinance term or scanner concept with explicit components. Teaches.
   *Example:* `A "gold" pick in my scanner isn't a buy signal. It's a 100/100 quality score across nine filters. ADX above 20, full EMA stack, no junk bio.`

5. **Confession** (~180-280 chars). Michael admits something — a checked-P&L moment, a missed entry, a recovery parallel. Ends with the lesson.
   *Example:* `Checked my P&L six times before lunch. Market was closed. I did this in recovery too. Trade your edge, not your mood.`

6. **Quick Tip** (~140-220 chars). One actionable trading or tooling tactic, stated as a rule.
   *Example:* `If your scanner can't show you which factor lit up, throw it away. Mine breaks every pick down: ema_stack 10, rsi 15, macd 5.`

7. **Data Truth** (~180-280 chars). A real closed trade with the unflattering math. Capital at risk. Days held. Net P&L. The kind of number nobody posts.
   *Example:* `DDD wheel closed today. 113 days, 6 cycles, $40.93 net, 32% on $128 of capital. Nobody posts boring math.`

---

## Length distribution (across 21 notes)

- **2 micro** (Ultra-Short Truth, ≤80 chars)
- **4 short** (~120-180 chars)
- **11 medium** (~180-280 chars)
- **4 long** (~280-400 chars, mostly Confession or Data Truth)

---

## Topic mix (across 21 notes)

Weight by what converted last week. Default mix if no PERFORMANCE_LAST_WEEK:

- **9 notes** on the scanner / dossier (gold picks, EMA stack, ADX, RSI thresholds, quality filters, regime notes)
- **5 notes** on closed wheel trades or open positions (real P&L, real tickers, real days held)
- **3 notes** on recovery wisdom mapped to trading discipline (AA/NA → position sizing, FOMO, P&L checking)
- **2 notes** on Sam the Quant Ghost as a system (what she flagged, what she missed)
- **2 notes** that point at this week's WEEK_PILLAR article (one pre-publish tease, one post-publish reinforcement)

---

## Schedule

3 notes per day × 7 days, posted at:
- **7:30 AM ET** — morning hook (Imperative or Quick Tip works best)
- **12:15 PM ET** — midday Data Truth or Bold Claim
- **6:45 PM ET** — evening Confession or Definitional

Never schedule the same format back-to-back across slots.

---

## Output format

A single CSV with columns: `date, time_et, format, length_bucket, note_text, source_data_ref`.
Where `source_data_ref` cites which input field the data came from (e.g.,
`daily-picks.json#COST`, `blog_entries.json#DDD-close-2026-05-25`,
`week_pillar`).

Print the CSV inline. Do not write commentary above or below.

---

## Self-check before output

Before returning the CSV, verify:
- [ ] Zero em dashes across all 21 notes
- [ ] Zero rhetorical questions
- [ ] Every data-bearing note cites a real number from FRESH_DATA
- [ ] No two adjacent rows share a `format`
- [ ] Length-bucket distribution matches the rule above
- [ ] At least one note ties into the WEEK_PILLAR
