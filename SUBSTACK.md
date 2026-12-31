# Substack Article Instructions — Momentum Phinance

> For ALL AI agents writing Substack content. Read VOICE.md first. Then follow this.

## What Works (Based on Stats)

The Q1 Earnings Report is the gold standard. It pulled the highest engagement because it nailed every single one of these:

1. **Data with personality.** Every number has a joke or a life lesson stapled to it. "$638.18 paid out all-time. That's my total compensation since launch. Comes out to $127/month. I'm not getting rich yet. That's the point."
2. **Generated infographics instead of tables.** Substack cannot render markdown tables. Period. Generate dark-theme Bloomberg-terminal-style images for any data that would normally be a table. Inline them in markdown with `![caption](filename.png)`.
3. **Real numbers from real APIs.** Not hypothetical. Not "approximately." Pull from Stripe, Tradier, Tastytrade, screener JSON. Show the receipts.
4. **Self-deprecation that builds trust.** "I saw the momentum breaking and I stayed in the bar too long." Admitting losses is the content. Perfection is boring.
5. **Recovery wisdom drops.** AA/NA references woven naturally into trading metaphors. Not forced. Not preachy. Just real.
6. **Paywall placement that gives free readers value.** Free readers should get enough to be impressed. Paid content is the live portfolio, the next trade, the insider view.

## Hard Rules (NON-NEGOTIABLE)

### Formatting
- **NO EM DASHES (—). EVER.** Restructure the sentence. Use periods, commas, colons, or semicolons instead. This is Michael's #1 pet peeve. The previous agent used exactly zero em dashes and that's the correct number.
- **NO MARKDOWN TABLES.** Substack will render them as garbage text. Generate an image instead. Dark theme. Bloomberg aesthetic. Every single time.
- **Images inline in markdown.** `![Alt text](filename.png)` format so Michael can copy-paste the whole article from the GitHub preview. All images must be generated and saved in the article directory alongside the README.md.
- **CATEGORY-MIX SUBTITLE, NOT A BYLINE.** The line directly under the H1 is the subtitle, and the current convention for it is a category mix with percentages: `*Category X% | Category Y% | Category Z%*`. One to three categories from the working set (**Trading, Business, Mindset, AI, Research**), percentages summing to ~100, separated by ` | `. Real examples that shipped: `*AI 100%*`, `*Mindset 70% | Trading 30%*`, `*Business 45% | AI 35% | Trading 20%*`. It tells the reader the blend of the post at a glance. NEVER put a byline there ("by Michael", "Momentum Phinance", any name) and do NOT use the old `*Tags: keyword, keyword*` format. The author is credited once, in the `~ Michael` signature at the very end. The pusher (`tools/push_substack.py`) passes this line straight through as the Substack subtitle.
- **COLORED TEXT for the skimmer line.** Substack has a native text color tool, and the pusher maps `<span style="color: #ff4fa3">**the line**</span>` to it. Use one color, always on **bold**, only on the single sentence per section a skimmer should catch (the brandlab360 move). Pink `#ff4fa3` in October to match the ribbon covers. Headings can't be colored, and pure black is ignored.
  **Verify before and after every push.** If `post.md` contains zero `<span style="color:` lines, the push ships an uncolored post silently and nobody notices until Michael does. After pushing, read the live draft back and confirm `textStyle` marks with a real color are present. Nothing colors itself.
  **Never fix colors by re-pushing.** `push_substack.py` and any whole-body PUT rebuild the draft from the markdown and throw away whatever Michael edited in the browser. If the draft already has his hand edits, color in place with `tools/substack_draft_color.py <id> "phrase=pink!"` instead, and make sure his draft tab is closed first or the editor's autosave reverts it.
- **POST TAGS are separate from the subtitle.** Substack's real discovery tags (e.g. `AI`, `investing`, `Research`) are a small curated set. Put `<!--tags: AI, investing-->` on its own line in `post.md` and the pusher adds them. It only uses tags that already exist on the publication, and says so when one does not. Not every post needs them.

### Voice
- Open with the strongest, most controversial take. Not "In this article, we will discuss..."
- Short paragraphs. 3 sentences max per paragraph unless telling a story.
- Bold key numbers and takeaways. Readers skim. Make the scan worth it.
- PG-13 profanity. "bullsh*t", "damn", "hell" are fine. Keep it bar-conversation, not locker-room (save that for Discord).
- No passive voice. No hedging. No "it could be argued that."

### Before You Draft
Search Michael's own pre-AI posts for the topic and tickers first:
`grep -i "<ticker or topic>"` against the `body` fields in `data/afterhour/mphinance.json`
(only posts before 2026-01-31 are AI-free, see VOICE.md "What This Voice Is Allowed To Do").
Past calls on the same ticker are receipts, and his own earlier jokes on the topic are callbacks.
Reading VOICE.md alone produced a draft that was rule-compliant and still too tidy; searching the
corpus is what surfaced the material that made it sound like him.

### Every Post
- **Charts for every ticker you discuss.** A post that talks setups with no chart is not done.
  TraderMatrix gamma charts first when Michael supplies them; otherwise `mcp__momentum__generate_chart`
  (EMA chart) plus `mcp__traderdaddy__get_apex_levels` for the options picture. Never let an image
  model draw numbers (Gemini rendered "80085" as "80008,5").
- **NO FOOTER BLOCKS (hard rule, 2026-11-08).** Michael does not want recap blocks bolted
  onto a post: no `> **TLDR: ...**` blockquote, no summary paragraph, no "honest numbers"
  round-up, no closing back-matter. The post opens with the hero image and then the first
  line of the story. This supersedes the earlier TLDR-blockquote layout note below.
- **Layout** (`tools/push_substack.py` renders all of it): `<!--subscribe-->` goes right after
  the intro, before the story starts; `<!--share-->` goes right before `<!--paywall-->`, because the closing
  share line is behind the paywall and free readers never see it; section headings lead with the
  ticker as `$GILD` so it renders as a Substack cashtag chip; a list holds only like items.
- **TraderMatrix links, before the paywall:** [tradermatrix.pro](https://www.tradermatrix.pro/?ref=MPHINANCE)
  (say it's his referral link) and [youtube.com/@TraderMatrixHQ](https://www.youtube.com/@TraderMatrixHQ).

### Structure
Every Substack article follows this skeleton:

```
1. Title (the H1 headline)
2. Category-mix subtitle (`*Trading 60% | Mindset 40%*` style. NOT a byline. Not the old `Tags:` format.)
3. Hero image (generated, dark theme, article title + key stat)
4. Bold opener (1-2 paragraphs, hook the reader immediately)
5. Context section (what's happening in the market RIGHT NOW)
6. The meat (data + generated infographics + personality)
7. The turn (where you teach the real thing. Just teach it. NEVER announce it with "Here's the truth," "Real talk," or "Let me be honest." Those are banned.)
8. <!--paywall--> (if applicable. The pusher sets the real break and makes the post paid-only. One per post. Check it in the editor before publishing.)
9. Paid-only deep dive (live data, next trades, insider view)
10. CTA (subscribe nudge, never desperate)
11. No sign-off (retired 2026-11-27, see VOICE.md). NEVER a last name or a title. End on the last real sentence, then its own line: `[tradermatrix.pro](https://www.tradermatrix.pro/?ref=MPHINANCE)` (every post, added 2026-11-19).
12. Sources: link the claim inline where it's made (the number, the date, the ruling), never a `## Sources` dump at the bottom.
```

### Self-Edit Pass (required, before you call the draft done)

Writing the skeleton above is not the last step. Before treating a draft as finished:

0. Run the linter and fix everything it flags before a human sees the draft:
   `python3 tools/voice_lint.py <post.md>` (or `--draft <id>` for a draft already in Substack).
   ERRORs are hard bans and `tools/push_substack.py` refuses to push while any remain. WARNs are
   the staged contrasts, button endings, wind-ups and templated headings that kept shipping even
   with this checklist written down. Treat each one as guilty until you've reread the line.
   The linter is a floor: it can't see forced triads, aphorism-ending bullets or a moral bow,
   which is what steps 1-3 are for.
1. Reread it against VOICE.md's **"What This Voice NEVER Does"** list, tell by tell, including the humanizer-sourced patterns at the bottom of that section (not-X-but-Y, forced triads, inflated significance, borrowed authority, decorative bolding, etc.).
2. Mark every line that trips one of those patterns.
3. Rewrite only those lines. Don't restructure lines that didn't trip anything.
4. Confirm nothing you cut was a fact (a number, date, quote, name) rather than a tell. Facts don't get cut to fix rhythm.

Skipping this pass is how a draft that followed every formatting rule still reads like an AI wrote it. Do it every time, not just when the draft "feels off."

### Image Generation Rules
- **Theme:** Dark background (#0a0a0a or #111), neon green (#00ff41) for bullish/good, gold (#f0b400) for caution, red (#e53935) for danger. Monospace or clean sans-serif fonts.
- **Style:** Bloomberg terminal meets hacker aesthetic. Data-dense but readable. No clip art. No stock photos. No rounded-corner corporate nonsense.
- **Content:** Each image should replace what would be a table or a chart. Include the actual numbers. Make it look like something a quant would have on their screen.
- **Size:** Landscape orientation (roughly 1200x600 to 1200x800). Substack renders these well.
- **Save location:** Same directory as the article README.md.

### Candlestick charts (Vero segments)
When an article needs a real intraday chart (a pattern that played out, a "call it" quiz card), don't hand-build it. Use the Vero segment renderer. It takes a Vero segment JSON and emits a landscape dark-theme candlestick PNG in the house KLineChart style (green #00d68f / red #ff4d6d, EMA + volume), so it drops straight into a draft and matches the Image Generation Rules above.

```bash
# teaser card ("Up or Down? You've got 3 seconds") — masks the future, hides the pattern label
.venv/bin/python tools/vero_segment_chart.py seg.json --out docs/articles/<slug>

# teaching card — appends the hidden continuation behind a REVEAL divider + labels the outcome and pattern
.venv/bin/python tools/vero_segment_chart.py seg.json --reveal --out docs/articles/<slug>
```

`seg.json` is a Vero `/segments/{id}/full` response (or any dump with `visible_candles` and, for `--reveal`, `hidden_candles`). The chart library is vendored under `tools/vendor/`, so rendering needs no network (works in CI and web sessions); it only needs Playwright + Chromium, same as `tools/kline_chart.py`. Output PNG lands in `--out`; inline it in the article with `![alt](chart.png)` like any other generated image.

### Article Directory Structure
```
docs/articles/{article-slug}/
  README.md          # The article text (copy-paste to Substack)
  hero_banner.png    # Hero image
  infographic_1.png  # Data visual 1
  infographic_2.png  # Data visual 2
  ...
```

## What Does NOT Work

- Wall-of-text paragraphs with no images. People leave.
- Generic market commentary that anyone could write. "The market was volatile this week." No. Show the ADX at 37.5. Show what the scanner actually found.
- Tables rendered as text. They look broken on Substack and on mobile.
- Corporate tone. Nobody subscribed to read a Morgan Stanley research note.
- Clickbait with no substance. The hook has to deliver.
- Em dashes. I swear to god. Not one.

## Ember's Role

Ember writes the Ghost Blog (blog_entries.json) and Discord recaps in her sarcastic voice. But the Substack articles are written as Michael. Ember is referenced in third person ("Ember found..."). Michael is the narrator. He built the tools, he's showing the data, and he's the one with the felony record and the recovery story. That's the voice.
