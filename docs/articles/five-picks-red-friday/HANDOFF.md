# HANDOFF — Red Friday post + engagement (pick up fast)

## DONE ✅
- **Second Substack draft edited & pushed live** → https://mphinance.substack.com/publish/post/201011754
  - Source: `docs/articles/five-picks-red-friday/README.md`
  - Tighter intro (names the 4 free stocks + paid teaser), ~2,130 words (trimmed).
  - Added Nokia **trade box** (entry $13.00–14.40 / targets $17.45→$20 / wrong below $12.80) + Nokia **fund-flow** evidence (Fidelity +57M).
  - All 6 cross-community shoutout links kept (the "resharing").
  - Two comment hooks added: intro "which am I dead wrong on?" + bottom "your ugliest red mark?".
- **First draft NOT deleted** (per your call). It's `201007832` ("Everything I Like Got Hit Friday…", the banter version) — kept as backup.
- **Engagement toolchain repaired** (was fully broken):
  - Fixed TS errors in `substack_social/engage.ts`.
  - `engage.ts` now reads `SUBSTACK_SID` from `secrets.env` (no more stale hardcoded SID).
  - Rebuilt the stale vendored lib: `vendor/substack-api/dist/` (ran `pnpm install` + rollup via `rollup.config.mjs`). Real `like()`/comment endpoints now compiled in (0 stub throws).
- **Proposed replies** for the 6 shoutout authors → `proposed_replies.md`.
- Created `notes_teaser.md` (Sunday Note) + `pinned_comment.md` (seed comment to pin).

## BLOCKER ⛔ — the 200-like run (root cause found: Cloudflare)
Toolchain is now FIXED and engage **authenticates** ("Authenticated as mphinance").
Two bugs fixed today to get there:
- The "Not connected" error was a **stale COPY** of the lib: `substack_social/node_modules/substack-api/`
  is a *copy* (not a symlink) of the `file:` dep, so rebuilding `vendor/.../dist` didn't reach it.
  Fixed by copying `vendor/substack-api/dist/{index.js,index.d.ts}` → `node_modules/substack-api/dist/`.
  **If you ever `npm install` in substack_social again, re-copy the dist (or switch the dep to a symlink).**

The REMAINING blocker is Substack-side, not ours:
- `me.following()` → `GET /api/v1/user/<id>/subscriber-lists?lists=following` now returns **403 Cloudflare
  "Just a moment…" challenge** from this datacenter IP. So it finds 0 followed profiles → 0 likes.
- Your user_id (read-only): **108093971**. `/handle/options` and the drafts API are NOT challenged; only the
  subscriber-lists endpoint is.
- **Do NOT try to defeat Cloudflare.** This very likely works from your normal box (Venus/sam2, residential IP)
  where the challenge passes. Re-run engage there. If it 403s there too, the engage flow needs a different
  (non-challenged) way to enumerate following, or do the likes manually.

### Exact command to run engage
```bash
cd /home/mph/mphinance/substack_social && ./node_modules/.bin/ts-node --transpile-only \
  --compiler-options '{"module":"commonjs","target":"es2020","esModuleInterop":true,"ignoreDeprecations":"6.0"}' \
  engage.ts
```
(Note: Claude auto-mode permission classifier blocks this as an external write — approve the prompt when re-running.)

## NEXT (in order)
1. Fix the `testConnectivity()` false-negative (or short-circuit it) so the like-run completes.
2. Run engage → likes up to 200 posts + writes reading list to
   `/home/mph/.gemini/antigravity/brain/09965367-b7d3-42a0-94cf-f9897122b399/artifacts/substack_reading_list.md`
3. From that list, draft one-sentence replies for every post (same format as `proposed_replies.md`).
4. Post the Sunday Note (`notes_teaser.md`) + pin the seed comment (`pinned_comment.md`) when the post goes out.
