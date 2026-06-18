# She's Six Months Ahead Of Me. I'm One Thing Ahead Of Her.

*Tags: substack automation, AI content systems, claude code, claudia faith, content infrastructure, real P&L*

![hero](hero_banner.png)

Last weekend I started building a Substack Notes scheduler. By Sunday night I had a half-broken Python script, a Chrome cookie problem, and a vague plan to write the prompt that would generate my Notes for me.

This morning I read five posts from [@claudiafaith](https://substack.com/@claudiafaith) and realized she shipped the whole thing in **January**. Open source. For free. With the prompt included.

## Who She Is

Claudia Faith runs **Level Up with AI** and **Wander Wealth**. She has 17,000+ subscribers. She has a Master's in AI from before ChatGPT existed. And in the last five months she has publicly built, post by post, what is essentially the complete content automation system every solo creator on Substack is trying to figure out.

I am one of those solo creators. I was figuring it out by hand. Badly.

So here is the post where I give her the credit she deserves, walk you through her exact lineage so you can copy it like I did, and then close with the one structural thing about my setup that hers doesn't have. Not because I'm better. Because we are solving a different problem.

## Five Things She Got Right (With Dates)

This is the lineage in order. Every single post is free except the last two. Every single one is on her Substack right now. She has been quietly publishing the user manual for the last six months and almost nobody noticed.

![lineage](infographic_lineage.png)

**📍 January 23. The Notes Scheduler.** A free Chrome extension that batch-posts Substack Notes at scheduled times. She built it in an afternoon with Claude. It got 168 hearts and it replaced the $30/month tools people were paying for. She gave it away because, in her words, the point was "never paying for simple tools again."

**📍 January 28. Trained Claude Code To Write Like Her.** One CLAUDE.md file, one terminal command. Output: headline, subtitle, SEO summary, header image prompt, full article in her voice, Notes teaser, three email subject lines. Eight deliverables from one topic. 78 hearts. This is the post that made me realize I was doing the same thing badly across five different scripts.

**📍 February 4. Carousel Images In 10 Minutes.** Claude Code calls a Python script. The script calls Gemini Imagen. Five consistent slides per article, dark theme, monospace. Zero Canva. She published the full folder structure and the script. 102 hearts.

**📍 February 12. One Folder, Three Newsletters.** She moved her three publications into one project folder, one CLAUDE.md, three voice profiles. The folder is the agent. Her quote: "I accidentally built a content production agent." 133 hearts. This is the structural insight that takes you from "I have prompts" to "I have infrastructure."

**📍 May 20. The Feedback Loop.** Puppeteer scrapes her Substack dashboard every Sunday. Reads the last seven days of Notes performance. Feeds the data into a prompt that generates next week's 21 Notes, weighted by what actually converted to subscribers. The full Step-3 prompt is published in the post. 32 hearts and that one is going to age like wine.

That's the playbook. Five stages, four months, all public.

## Here's The Truth About Her System

The whole stack is downstream of her newsletter. Notes drive engagement. Engagement drives subscribers. Subscribers drive paid conversions. Paid conversions fund the next round of content. It is a beautifully closed loop and every part of it optimizes for the next part.

Her conversion target is **more newsletter subscribers**, and every dollar of infrastructure she has built points at that target. The voice file makes her writing more recognizably hers. The scheduler makes her Notes hit at peak windows. The agent makes the whole thing repeatable on a Sunday morning in 20 minutes.

This is good engineering. I am not subtweeting her. I am the guy who just spent a weekend trying to build a worse version of the same loop.

## What I Stole This Weekend

Past tense on purpose. I did this work before I wrote this post.

- **The CLAUDE.md voice file pattern.** I had VOICE.md and SUBSTACK.md as separate docs the agent had to assemble. This weekend I consolidated their behavior into a single Claude Code skill at `.claude/skills/draft-article/SKILL.md` so the agent loads both at every invocation. Her pattern, applied.
- **The one-command article driver.** Built it. Claude Code skill that takes a topic and emits the whole `docs/articles/<slug>/` folder including matplotlib infographics, a Notes teaser, three email subjects, and a CSV of promotional Notes. This article is the driver's first test run.
- **Her Imagen image script.** Ported it almost verbatim from her February 4 post into `scripts/generate_imagen_image.py`, with credit at the top of the file. Now I have a real generated-image path for hero banners and illustrative shots where my matplotlib Bloomberg infographics would be the wrong fit. Different tools, different jobs.
- **The Sunday cadence.** She runs her whole pipeline in 20 minutes on Sunday morning. That is discipline, not engineering. Working on it.

## What I'm Not Stealing

- **Her Chrome extension scheduler.** I already have `substack_poster.py` and `substack_dossier.py` that talk to Substack's draft API via cookie auth. Different shape, same result.
- **The conversion target.** Hers optimizes for newsletter subscribers. Mine should optimize for ticker-page clicks. Different downstream, different signal.

## The One Thing My Setup Does That Hers Doesn't

Her stack is closed. Content drives engagement, engagement drives subscribers, subscribers fund the next round of content. Beautifully tight, fully self-referential. The whole thing optimizes for one signal: subscriber conversion.

Mine is open. It has two ends that point at things outside the writing itself.

**End one is intake.** I read 47 other Substacks systematically. `engage.ts` likes 200 recent posts across the people whose work I respect. There's a research dossier folder in this repo that profiles other creators' systems before I write about them. The dossier I wrote on [@claudiafaith](https://substack.com/@claudiafaith) before writing this post is sitting in `substack_social/data/research/`. The intake side gives me a signal her dashboard can't see: what's actually being built and said in the corners of Substack her own readers aren't telling her about.

**End two is P&L receipts.** When I publish that I made **$140.93 wheeling a $2 stock over 113 days for a 32% return on capital**, that number is sitting in a JSON file in this repo because it actually happened in my Tradier account. Every assignment, every roll, every commission. I can show you the timestamp on the fill. When I publish that I'm **$591 deep on the BTG wheel and still grinding**, that's because there is a position open in the Momentum Phund right now. Subscriber capital. $470 deployed at the start.

The content is a byproduct. Of reading and of trading. Two real-world inputs, both running independently of whether anyone reads the newsletter.

![downstream](infographic_downstream.png)

Both stacks are valid. Hers compounds on engagement signal. Mine compounds on attention paid plus P&L produced. The reason I'm pointing this out is not to score points. It's because if you are reading this and trying to figure out which approach to take, the answer depends on what you have downstream of your writing AND upstream of it.

If you have a real-world system on either end, a portfolio, a practice, a research habit, a building habit, your content should be downstream of one and upstream of the other. The data backbone gives the writing weight that voice training alone can't. Numbers that actually exist hit different. So does signal that comes from outside your own feed.

If you don't have either end yet, **build Claudia's loop**. It is the fastest path from zero to traction and she has documented every single step.

## What I Actually Did This Weekend

Receipts, in order:

1. **Subscribed to Wander Wealth.** $10/month for access to the paid posts she's gated behind it (the updated viral Notes prompt from February 19 and the voice extraction prompt from February 26). Cheapest consulting I will buy this year.
2. **Built the one-command article driver.** Lives at `.claude/skills/draft-article/SKILL.md`. Single topic in, full `docs/articles/<slug>/` folder out (README, generate_images.py, Notes teaser, email subjects, promo Notes CSV). This article is the first test run.
3. **Built v0 of the conversion-feedback infrastructure.** `pull_notes_perf.py` at repo root. Pulls own Notes performance weekly with hearts, comments, restacks. UTM-tag-on-outbound and the click-attribution join with `traffic_logger_v5.py` come next week, so I can rank by ticker-page clicks instead of hearts.
4. **Ported her Imagen carousel script.** `scripts/generate_imagen_image.py`. Near-verbatim from her February 4 post with my secrets.env convention swapped in. Credit at the top of the file. I now have generative-image capability for hero banners and illustrative work alongside the matplotlib Bloomberg infographics I already use for data.
5. **Open-sourced the intake half of my stack as a public gist.** Two files: the dossier-research prompt I used on Claudia in the first place, and a Python script that pulls any public Substack's archive and notes so the prompt has real data to work with. Use it on her. Use it on me. Use it on your favorite creator. Link in the closer.

## Closing

Claudia is the only person on Substack right now who I can point at and say: she is shipping faster than I am and she is doing it more publicly. That is not a small thing. The whole internet is full of AI consultants gating their playbooks behind $2,499 cohorts. She put hers in 200 free hearts.

In recovery, the first step is admitting you can't do this alone. The second step is admitting someone else has already figured out the part you're stuck on. I have a sponsor for the trading side. As of this week, I'm taking notes from [@claudiafaith](https://substack.com/@claudiafaith) on the publishing side.

The crown is hers. I'm grateful to be in the room.

If you came here from her work, welcome. The trades I publish are real. The numbers are real. The P&L is real. Stick around and you'll see why.

[Subscribe to Momentum Phinance](https://mphinance.substack.com/subscribe) to follow The Phund. Or just follow Claudia. Honestly, do both.

\- Michael, Managing Partner, The Phund

---

**P.S. The gift.** [Substack Research Dossier](https://gist.github.com/mphinance/70b85606205398ce5a9fff81189c61a0) is a public gist with two files: a prompt that takes a creator's handle and produces a full dossier in the format I used on Claudia, and a Python script that pulls any public Substack's archive and notes so the prompt has real data to work with. Use it. Improve it. Tag me if you build something cool with it.
