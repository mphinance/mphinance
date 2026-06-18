# Substack Research Dossier — The Prompt

> Paste this into Claude Code (or any LLM) along with the JSON file produced
> by `pull_substack_data.py`. The output is a markdown dossier you can save,
> share, and reference.

---

You are producing a research dossier on a Substack creator. The input is a single JSON file produced by `pull_substack_data.py` containing the creator's profile, last N posts, and last N notes.

Your output is one markdown file. Follow the structure below exactly. Be specific. Cite real numbers. Quote when it helps. Do not editorialize beyond what the data supports.

---

## Input

A path to a JSON file with this shape:

```
{
  "profile": { handle, user_id, name, bio, subscriber_count, primary_publication, primary_publication_url },
  "posts": [ { slug, title, subtitle, date, url, audience, hearts, comments, body_text, body_length, external_links } ],
  "notes": [ { note_id, posted_at, body, hearts, comments, restacks } ]
}
```

---

## Output structure

### 1. Header
```
# Research: @<handle> — <name>
*Pulled <date> via substack-research-dossier*
```

### 2. Profile snapshot
- Handle, user_id
- Display name + any byline aliases visible in the data
- Bio (quoted verbatim)
- Primary publication name + URL
- Subscriber count if known
- Any external sites linked from posts (their funnel — list later in section 4)

### 3. Last N posts (table)

A markdown table with columns: Date, Title, Hearts, Comments, Audience (free/paid), URL.

Sort newest first. Bold the highest-engagement row.

### 4. Last N notes (table)

A markdown table with columns: #, Date, Hearts, Comments, Restacks, Excerpt (first 80 chars).

Filter out empty-body restacks unless restacks > 5. Note any patterns: which note formats appear (story, imperative, ultra-short, data drop, confession, etc).

Add a one-line **Median engagement** summary: median hearts, median comments. Flag the top performer.

### 5. Hyperlinks followed

Two sub-tables:
- **External properties** (their funnel): every unique external URL found in post bodies + what it appears to be (consultancy, course, product, lander, scheduler tool, etc). Best guess from the URL and surrounding link text.
- **Cross-links within their Substack network**: posts that link to other Substack publications or their own back-catalog.

### 6. Their published playbook (if applicable)

If 2+ posts in the input describe a system, workflow, or repeatable process the creator uses, read those posts carefully and reconstruct:

- The **stages** in order with dates
- The **tools** they name (scripts, prompts, SaaS, file structures, scheduling)
- Any **prompts they published verbatim** (quote them)
- The **insight they call out** — usually a counterintuitive line, often a number that surprised them

Format this as a chronological lineage. Example shape:

```
1. **<date> — <stage title>** (N hearts). One sentence describing what shipped.
2. **<date> — <next stage>** (N hearts). ...
```

### 7. What's relevant for you (the reader)

This is the only section where you editorialize. Three to five bullets, each starting with what you'd take from this creator's system and how it applies to a different creator's stack.

Examples:
- "The voice file pattern is directly applicable to anyone running multi-pub content"
- "Their scheduling-tool insight (conversion-per-note, not hearts) flips how I'd measure my own Notes"

---

## Self-check before output

- [ ] Every number in the dossier appears in the input JSON. No invented stats.
- [ ] No more than 4-5 sentences of paraphrase per playbook stage.
- [ ] If a post is paywalled (`audience: only_paid`), say so. Don't fake the contents.
- [ ] Section 7 names specific takeaways tied to specific input posts, not generic creator advice.
- [ ] Output is one markdown file. No surrounding commentary.

---

## Example output

For a worked example of this format, see the dossier on [@claudiafaith](https://substack.com/@claudiafaith) at the [Momentum Phinance repo](https://github.com/mphinance) (file: `substack_social/data/research/claudiafaith_2026-05-25.md`). That's the dossier that motivated this gist.

---

## Credits

Built by [@mphinance](https://substack.com/@mphinance). Inspired by [@claudiafaith](https://substack.com/@claudiafaith)'s output-side automation playbook. If you build something useful on top of this, tag both of us.
