# Substack Research Dossier — Intake Half Of The Creator Stack

A small public gist for Substack creators who want to **research other Substacks systematically** instead of doom-scrolling them.

Two files:
- **`pull_substack_data.py`** — fetches the public archive + notes for any Substack handle. No auth required, just `pip install requests`.
- **`research_substack_prompt.md`** — a Claude Code-style prompt that takes the JSON the script produces and writes a dossier in a clean reusable format: profile, last N posts, last N notes, followed-hyperlinks, lineage analysis, takeaways.

## Why this exists

[Claudia Faith](https://substack.com/@claudiafaith) has published the most generous public playbook on Substack content automation I've ever read. Five posts, four months, the whole stack laid out. Voice training, multi-newsletter agents, conversion feedback loops, the works. If you write on Substack and you're not following her, fix that.

Her stack is incredible at the **output half** of being a creator. Writing, publishing, optimizing what you put out.

The **intake half** — reading other creators systematically, finding what's resonating in your niche, knowing who to engage with, doing real research before you write — is the thing she hasn't published a system for. So I'm putting mine up.

## How to use it

```bash
pip install requests
python3 pull_substack_data.py claudiafaith --posts 15 --notes 30
# writes ./claudiafaith_data.json
```

Then open the prompt in Claude Code (or paste it into any LLM with the JSON file attached) and tell it: "Run the dossier process on `claudiafaith_data.json`."

You'll get back a markdown dossier you can save, share, and reference. It's the same format I used to dossier Claudia before writing my "She's six months ahead of me" post. You can read the post and the dossier side by side — that's exactly the workflow.

## What it pulls

- **Profile**: handle, user_id, bio, follower count, primary publication, byline links
- **Last N posts**: titles, dates, reactions, comments, full body for free posts (truncated teaser for paid)
- **Last N notes**: text, hearts, comments, restacks
- **External hyperlinks**: any external URL the creator linked to in posts (their funnel)

## What it doesn't pull

- Anything behind a paywall (you need a sub for that)
- Anything private (DMs, draft posts, dashboard analytics)
- The full text of comments

## Credits

Built by [@mphinance](https://substack.com/@mphinance), inspired by [@claudiafaith](https://substack.com/@claudiafaith)'s output stack. If you build something on top of this, tag both of us so we can see what you made.

## License

MIT. Take it, fork it, improve it.
