# Decode brief (shared by all 5 agents)

Goal: for ONE fully-paywalled finance Substack, take its 5 most recent posts and infer, as specifically as the public evidence allows, what is BEHIND the paywall in each: tickers, direction, entry/stop/target levels, the verdict/recommendation, the trade structure (shares/options), and the section contents.

Today is 2026-11-11.

## Hard rule: public evidence only
Do NOT try to get the paid text. No cookies/logins, no paywall-bypass tricks, no "remove paywall" sites, no leaked copies, no archive snapshots of the full text, no guessing private URLs. If you stumble on full paid text, don't use it, say so. The experiment is inference, not extraction.

## Evidence you may use
1. `/tmp/sscan/<sub>_preview.json` (already pulled): per post title, subtitle, free_text (everything shown before the paywall, often incl. a Table of Contents), headings, image URLs in the free part, wordcount (the TOTAL post length, so wordcount minus free_words = hidden words), reactions, restacks, comments.
2. The author's OTHER public posts: the archive at https://<sub>.substack.com/api/v1/archive?sort=new&limit=50&offset=N (use curl with a browser UA, sleep 1-2s between calls, back off on 429). LATER posts' free previews often reveal EARLIER paid picks ("our top pick APP did 25-30%"). Older free posts reveal the method/template.
3. Their public Substack Notes, X/Twitter, StockTwits, YouTube, podcasts (WebSearch/WebFetch). Authors routinely tease the ticker or chart for free there.
4. Free-preview images: download into a fresh empty dir under /tmp/sscan/img_<sub>/ and Read them (charts often show the ticker + levels).
5. Market data: what each named/suspected ticker actually did since the post date (MCP tools: ToolSearch "TDPro" or "Trading" for snapshot/historical/technicals; or any quote source). Use it to (a) back out likely entry levels from stated facts, (b) check whether calls they later bragged about match.
6. The template: if 3 posts share a structure ("Weekly Trade Plan"), and older FREE ones exist, the free ones show what the paid sections contain.

## Output
Write `/tmp/sscan/decode_<sub>.md`:
- 3-line profile: what the pub is, price if findable (about page / subscribe page public pricing), cadence, how much they give free (avg free words vs total, TOC yes/no, teaser style).
- Per post (5): title + date + url; "Hidden: ~N words"; **Decoded** bullets (each tagged CONFIRMED = stated in public source with link / LIKELY = strong inference / GUESS); the key evidence; and if a ticker call was made, how it has traded since (number, source).
- A "How their paywall sells" section: 3-5 concrete tactics the free part uses to make you pay (for Michael, who runs a free-first Substack with partial paywalls and is studying all-paid pubs).
- A one-line "decode score": what fraction of the paid value you think you recovered.
Keep it tight, no filler, no em dashes. Return a ~150-word summary as your final message.
