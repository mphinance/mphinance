#!/usr/bin/env node
// gamma_tomorrow.mjs — "Tomorrow's Map": one picture that says where price gets
// dragged, where it stalls, and where the floor drops out, before the bell.
//
// The thesis this chart encodes: net GEX per strike is a map of how hard dealers
// have to hedge at each price. Big positive = they sell rips / buy dips (damped).
// Big negative = they chase (amplified). Thin = nothing happens, price travels.
//
// Usage:
//   node gamma_tomorrow.mjs SPY [--out /tmp/gamma] [--band 1.4]
//
// Keys: .env_td_api (bare X-API-Key on one line). Same convention as render_chart.mjs.

import { readFileSync, mkdirSync, existsSync, writeFileSync } from 'fs';
import { join, resolve, dirname } from 'path';
import { homedir } from 'os';

const PW_HOME = join(homedir(), '.claude/skills/mph-figure/node_modules/playwright/index.mjs');
const { chromium } = await import(existsSync(PW_HOME) ? PW_HOME : 'playwright');

const DEV_BASE = 'https://api.traderdaddy.pro/api/v1';
const UA = 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36';

// Gamma Map palette (docs/gex-chart/index.html).
const C = {
  bg: '#0a0a0e', panel: '#101018', line: '#1c1c28', text: '#e6e6ee', dim: '#8a8aa0',
  call: '#00d68f', put: '#ff4d6d', flip: '#a855f7', pin: '#ffb000',
  green: '#00ff88', cyan: '#00f3ff', coral: '#ff5c6c',
};

function repoRoot(start) {
  let d = resolve(start);
  for (let i = 0; i < 8; i++) {
    if (existsSync(join(d, '.env_td_api'))) return d;
    const up = dirname(d);
    if (up === d) break;
    d = up;
  }
  return null;
}
const ROOT = repoRoot(process.cwd()) || repoRoot(new URL('.', import.meta.url).pathname);
const KEY = readFileSync(join(ROOT, '.env_td_api'), 'utf8').trim();

// The dev API caps at 30 requests/minute. Two calls per run is nowhere near it
// in normal use, but iterating on the chart trips it constantly, and dying on a
// rate limit halfway through is a silly way to lose a render.
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
const api = async (path, tries = 4) => {
  for (let n = 1; ; n++) {
    const r = await fetch(`${DEV_BASE}${path}`, {
      headers: { 'X-API-Key': KEY, 'User-Agent': UA },
      signal: AbortSignal.timeout(30000),
    });
    const j = await r.json().catch(() => ({}));
    if (j.success) return j.data;
    const limited = r.status === 429 || /requests per minute/i.test(j.message || j.error || '');
    if (!limited || n >= tries) throw new Error(`${path}: ${j.message || j.error || r.status}`);
    const wait = 20000 * n;
    console.log(`rate limited, waiting ${wait / 1000}s (attempt ${n}/${tries})`);
    await sleep(wait);
  }
};

// ── args ────────────────────────────────────────────────────────────────────
const argv = process.argv.slice(2);
const sym = (argv.find((a) => !a.startsWith('--')) || 'SPY').toUpperCase();
const arg = (k, d) => { const i = argv.indexOf(`--${k}`); return i >= 0 ? argv[i + 1] : d; };
const OUT = arg('out', '/tmp/gamma');
const BAND = parseFloat(arg('band', '1.4')) / 100;   // % of spot drawn above/below

const gex = await api(`/gex/${sym}`);
// The dev API only keeps snapshot history for a whitelist of index ETFs and
// megacaps. Everything else (single names like ASTS) gets 1-minute regular-
// session bars from Yahoo, reshaped to the same {snapshotTime, spotPrice} rows.
const hist = await api(`/gex/${sym}/historical?hours=168`).catch(async (err) => {
  if (!/only available for/i.test(err.message)) throw err;
  console.log(`no TDPro history for ${sym}, using Yahoo 1m bars`);
  const r = await fetch(`https://query1.finance.yahoo.com/v8/finance/chart/${sym}?interval=1m&range=7d`, {
    headers: { 'User-Agent': 'Mozilla/5.0' }, signal: AbortSignal.timeout(30000),
  });
  const res = (await r.json())?.chart?.result?.[0];
  if (!res?.timestamp) throw new Error(`${sym}: no price history from TDPro or Yahoo`);
  const close = res.indicators.quote[0].close;
  return res.timestamp
    .map((t, i) => ({ snapshotTime: new Date(t * 1000).toISOString(), spotPrice: close[i] }))
    .filter((p) => p.spotPrice != null);
});
const matrix = await api(`/gex/${sym}/matrix`).catch(() => null);

const spot = gex.spotPrice;
const flip = gex.gammaFlipLevel;
const magnet = gex.maxGammaStrike;
const lo = spot * (1 - BAND), hi = spot * (1 + BAND);

// ── only count gamma that will still be here tomorrow ───────────────────────
// The snapshot's byStrike includes contracts expiring at tonight's close. Those
// are the loudest strikes on the board and they are gone by the open: on 9/23
// net GEX went from +$0.17B to -$2.09B across the bell as 0DTE rolled off. A map
// OF tomorrow built from a book that evaporates tonight is a map of nothing.
const etParts = (d) => {
  const f = new Intl.DateTimeFormat('en-CA', {
    timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit',
    hour: '2-digit', hour12: false,
  }).formatToParts(d).reduce((a, x) => ((a[x.type] = x.value), a), {});
  return { date: `${f.year}-${f.month}-${f.day}`, hour: parseInt(f.hour, 10) };
};
const todayET = etParts(new Date()).date;
let survivors = null, expiringShare = 0;
if (matrix?.rows?.length) {
  const live = matrix.expirations.map((e) => e > todayET);
  const sum = (arr, mask) => arr.reduce((a, v, i) => a + (mask[i] && v ? v : 0), 0);
  const all = matrix.expirations.map(() => true);
  survivors = new Map(matrix.rows.map((r) => [r.strike, sum(r.gex, live)]));
  // Summing signed gamma and THEN taking abs let a row's surviving magnitude
  // exceed its total (offsetting signs cancel in the total but not in the
  // subset), which can drive the headline share negative on exactly the
  // heavy-0DTE days this was built to flag. Sum magnitudes per expiry instead.
  const absSum = (arr, mask) => arr.reduce((a, v, i) => a + (mask[i] && v ? Math.abs(v) : 0), 0);
  const tot = matrix.rows.reduce((a, r) => a + absSum(r.gex, all), 0);
  const kept = matrix.rows.reduce((a, r) => a + absSum(r.gex, live), 0);
  expiringShare = tot ? 1 - kept / tot : 0;
}

// ── the flip, measured three ways ───────────────────────────────────────────
// The API's gammaFlipLevel is a SIMULATED flip (TraderMatrix gammaExposure.ts,
// flipFromStrikes): it re-prices every contract at candidate spots, and it runs
// over the WHOLE book, including contracts that expire at tonight's close. The
// levels above are built from survivors only, so the flip is the one number on the
// map that is not on the same footing. Re-pricing needs per-contract IV, which the
// matrix does not carry, so the survivors-only flip cannot be simulated here. What
// can be computed is the cumulative zero-cross (running sum of net GEX from the
// lowest strike, interpolated, nearest to spot), on the survivors book and on the
// full book. Those two differ only by tonight's expiring gamma, so the gap between
// them is the 0DTE effect, and the gap to the API's number is the method.
// Logged into every ledger entry (`flips`) so the disagreement is measured, not
// guessed. None of these feeds a level or a grade.
//
// A bare level hides HOW the cross was found, and two very different books
// produce a number that looks the same. On 2026-12-22 the survivors proxy
// returned 795.48 against a 728.57 spot -- 66.9 points away, while the full book
// found no cross at all -- and it was logged beside 2026-12-24's 743.02 (2.8
// points away) as if they were the same measurement. So each call also reports:
//   n     -- how many times the running sum crosses zero. One cross means the
//            "nearest to spot" pick is the only candidate; many crosses mean the
//            pick is an arbitrary choice among a ladder oscillating around zero.
//   depth -- min(|cum min|, |cum max|) / max(...), i.e. how committed the sign
//            change is. A book that plunges deep negative under spot and climbs
//            deep positive above it has a real flip (0.68 on 2026-12-27). A
//            cumulative that only grazes zero on its way up scores near 0, and
//            whatever strike it clipped is not a flip at all.
// Nothing here feeds a level, a road or a grade; it is recorded so the gap to
// the API's simulated flip can be read later without re-guessing the method.
const cumulativeFlip = (pairs) => {
  const sorted = pairs.slice().sort((a, b) => a[0] - b[0]);
  let run = 0, best = null, n = 0;
  const cum = sorted.map(([k, v]) => ((run += v), [k, run]));
  for (let i = 0; i < cum.length - 1; i++) {
    const [k0, a] = cum[i], [k1, b] = cum[i + 1];
    if ((a > 0 && b < 0) || (a < 0 && b > 0)) {
      n += 1;
      const lvl = k0 + (Math.abs(a) / (Math.abs(a) + Math.abs(b))) * (k1 - k0);
      if (best == null || Math.abs(lvl - spot) < Math.abs(best - spot)) best = lvl;
    }
  }
  const runs = cum.map((c) => c[1]);
  const mn = Math.min(...runs, 0), mx = Math.max(...runs, 0);
  const span = Math.max(Math.abs(mn), Math.abs(mx));
  return {
    lvl: best == null ? null : +best.toFixed(2),
    n,
    depth: span ? +(Math.min(Math.abs(mn), Math.abs(mx)) / span).toFixed(4) : null,
  };
};
let flipSurvivors = null, flipFullBook = null, flipProxy = null;
if (matrix?.rows?.length && survivors) {
  const s = cumulativeFlip([...survivors.entries()]);
  const f = cumulativeFlip(matrix.rows.map((r) => [r.strike, r.gex.reduce((a, v) => a + (v || 0), 0)]));
  flipSurvivors = s.lvl;
  flipFullBook = f.lvl;
  flipProxy = { survivors: { n: s.n, depth: s.depth }, fullBook: { n: f.n, depth: f.depth } };
  console.log(`flip proxy | survivors ${s.lvl} (${s.n} cross${s.n === 1 ? '' : 'es'}, depth ${s.depth}) `
    + `| full book ${f.lvl} (${f.n} cross${f.n === 1 ? '' : 'es'}, depth ${f.depth})`);
}
// TradingView's flip cannot be read from a script; pass it by hand when you have
// it (--flip-tv 769.22) and it is recorded beside the others.
const flipTV = arg('flip-tv', null) != null ? parseFloat(arg('flip-tv', null)) : null;

const ladder = gex.byStrike
  .filter((s) => s.strike >= lo && s.strike <= hi)
  .map((s) => (survivors?.has(s.strike) ? { ...s, netGex: survivors.get(s.strike), gross: s.netGex } : s))
  .sort((a, b) => a.strike - b.strike);

// ── structure: read the ladder the way a trader would ───────────────────────
// A "wall" is a strike whose |netGEX| is a large share of the local book. An "air
// pocket" is a run of strikes that together carry less than one wall -- that is
// where price has nothing to lean on and covers ground fast.
if (!ladder.length) throw new Error(`no strikes within ${(BAND * 100).toFixed(1)}% of spot`);
const maxAbs = Math.max(...ladder.map((s) => Math.abs(s.netGex)));
// Relative-only thresholds will happily label a "ceiling" in a book with a few
// thousand dollars of gamma in it. The absolute floor lets the chart say the
// structure is too thin to read instead of inventing one.
// Default is sized for SPY. A single name's whole book can be a few $M, so
// --minwall (in $M) lets it be read on its own scale instead of as THIN BOOK.
const MIN_WALL = parseFloat(arg('minwall', '50')) * 1e6;
const WALL = Math.max(maxAbs * 0.28, MIN_WALL);
const thinBook = maxAbs < MIN_WALL * 2;

const above = ladder.filter((s) => s.strike > spot);
const below = ladder.filter((s) => s.strike < spot);

// The ceiling: the heaviest long-gamma strike above spot. Taking the FIRST one
// instead breaks whenever the positive stack starts right at spot -- you get a
// "ceiling" sitting below the gamma flip, which is nonsense.
const gate = above.filter((s) => s.netGex > WALL).sort((a, b) => b.netGex - a.netGex)[0] || null;
// A big SHORT-gamma strike above spot does not stop a rally. Dealers are short
// gamma there, so they must buy into strength: price accelerates through it.
// This is the mirror of the downside lesson ("a crowd, not a floor") and it was
// previously mislabelled WALL / "needs volume", telling a reader to fade a level
// the model's own physics says should rip.
const accel = above.filter((s) => s.netGex < -WALL && s.strike !== magnet && (!gate || s.strike < gate.strike))
  .sort((a, b) => a.netGex - b.netGex)[0] || null;
// The pin is whatever price is actually wrestling with, so it has to be local.
// maxGammaStrike from the API is the biggest strike in the WHOLE book, which on
// a day with a far-off put wall is six points away and not a pin at all.
const near = ladder.filter((s) => Math.abs(s.strike - spot) <= 1.5);
const pin = near.length
  ? near.slice().sort((a, b) => Math.abs(b.netGex) - Math.abs(a.netGex))[0].strike
  : magnet;
// No `|| {netGex: 0}` here on purpose. A missing strike used to default to 0,
// and `0 < 0` is false, so the tool printed "long gamma, so it settles" -- the
// calmest possible read -- exactly when it had no data.
const pinLvl = ladder.find((s) => s.strike === pin) || null;
const pinNet = pinLvl ? pinLvl.netGex : null;

// The brake: heaviest LONG-gamma strike between spot and the ceiling. Dealers
// sell rips there too, so a rally stalls into it long before it reaches the
// ceiling. Missing this is why 9/24's map said "nothing gives until 772" and
// then 9/25 topped at 770.29 and turned.
const brake = gate
  ? above.filter((s) => s.netGex > WALL && s.strike < gate.strike)
      .sort((a, b) => b.netGex - a.netGex)[0] || null
  : null;

// The floor: biggest short-gamma strike below spot.
const floor = below.filter((s) => s.netGex < -WALL).sort((a, b) => a.netGex - b.netGex)[0] || null;

// Walk DOWN from spot the way price would. The first strike heavy enough to
// matter is the shelf (long gamma: something to lean on) or the trapdoor
// (short gamma: dealers sell into it). Below it, the strikes down to the put
// wall are either one CONTIGUOUS empty band or a grind.
//
// Contiguity is the fix. This used to collect every thin strike above the wall
// whether or not they touched, so on 2026-10-02 it printed "761 to 769 is
// empty" straight across a -$535M strike at 767. Same rules as the TraderMatrix
// chart-share port (backend/src/services/share/tomorrowMap.ts) -- change both.
const walk = below.slice().reverse(); // nearest first
const firstIdx = walk.findIndex((s) => Math.abs(s.netGex) >= WALL);
const firstHeavy = firstIdx >= 0 ? walk[firstIdx] : null;
const shelfLvl = firstHeavy && (!floor || firstHeavy.strike !== floor.strike) ? firstHeavy : null;

// The band that has to be empty: from the shelf (or from spot, when price is
// already standing in the air) down to the wall.
const bandTop = shelfLvl ? shelfLvl.strike : Infinity;
// The pin is never air: ASTS 2026-10-06 printed "57 PIN" inside "56 to 58,
// nothing here". When the pin sits under spot the band starts below it.
const between = floor
  ? walk.filter((s) => s.strike < bandTop && s.strike > floor.strike && (pin == null || pin >= spot || s.strike < pin))
  : [];

// The cushion: the best positive-gamma strike in that band. Dealers are long
// gamma there, so they buy into weakness -- structurally different from a big
// negative strike, which is a crowd, not a floor. Must carry a tenth of a wall
// to count; a $10M strike in a $1.4B book is not a bid.
const cushion = between.filter((s) => s.netGex >= WALL * 0.1).sort((a, b) => b.netGex - a.netGex)[0] || null;

// Air pocket: the band, but only if EVERY strike in it is thin.
let pocket = null;
if (floor && between.length >= 2 && between.every((s) => Math.abs(s.netGex) < WALL)) {
  pocket = {
    lo: Math.min(...between.map((s) => s.strike)),
    hi: Math.max(...between.map((s) => s.strike)),
    net: between.reduce((a, s) => a + Math.abs(s.netGex), 0),
    n: between.length,
  };
}

// ── the ledger: every map this tool publishes gets written down ────────────
// Without this the chart is a theory. With it, the left half of the picture can
// show whether last night's call actually happened, which is the only thing that
// makes the right half worth reading.
const LEDGER = join(ROOT, 'data/gamma_maps', `${sym}.json`);
let ledger = [];
let ledgerBroken = false;
if (existsSync(LEDGER)) {
  try {
    const parsed = JSON.parse(readFileSync(LEDGER, 'utf8'));
    if (!Array.isArray(parsed)) throw new Error('not an array');
    ledger = parsed;
  } catch (e) {
    // Treating this as "first run" and then overwriting would destroy the whole
    // grading history with no trace. Refuse to write instead.
    ledgerBroken = true;
    console.error(`LEDGER UNREADABLE (${e.message}) -- grading is off and nothing will be written. Fix ${LEDGER} by hand.`);
  }
}

const negGamma = gex.totalGEX < 0;
// When the flip sits on top of price it has no information: you get a crossing
// every few minutes and none of them mean anything. Say so rather than drawing
// two confident roads out of the same point.
const flipOnPrice = Math.abs(flip - spot) < spot * 0.0004;
const fmtM = (v) => {
  const a = Math.abs(v);
  if (a >= 1e9) return `${v < 0 ? '−' : ''}$${(a / 1e9).toFixed(2)}B`;
  if (a < 10e6) return `${v < 0 ? '−' : ''}$${(a / 1e6).toFixed(1)}M`;
  return `${v < 0 ? '−' : ''}$${Math.round(a / 1e6)}M`;
};
const oiFmt = (v) => (v >= 1000 ? `${Math.round(v / 1000)}k` : String(Math.round(v)));

// Daily OHLC (Yahoo). Used by the yardstick every run and by --regrade. The
// intraday feed only reaches ~5 sessions back, so this is the only long history
// the tool has.
async function fetchDailyBars(symbol) {
  const yr = await fetch(`https://query1.finance.yahoo.com/v8/finance/chart/${symbol}?interval=1d&range=1y`, {
    headers: { 'User-Agent': 'Mozilla/5.0' }, signal: AbortSignal.timeout(30000),
  }).then((r) => r.json());
  const res = yr?.chart?.result?.[0];
  if (!res?.timestamp?.length) throw new Error('daily chart feed returned no bars');
  const qq = res.indicators.quote[0];
  return res.timestamp
    .map((t, i) => ({ d: new Date(t * 1000).toISOString().slice(0, 10), o: qq.open[i], h: qq.high[i], l: qq.low[i], c: qq.close[i] }))
    .filter((b) => b.c != null && b.h != null && b.l != null);
}

// ── price history: 1-min spot, grouped by session ───────────────────────────
const dayKey = (d) => d.toISOString().slice(0, 10);
const allPts = hist.map((p) => ({ t: new Date(p.snapshotTime), px: p.spotPrice }));
const allSessions = [...new Set(allPts.map((p) => dayKey(p.t)))];

// How far price typically gets from where it started. Measured against the PRIOR
// close, not intraday high-to-low, because that is exactly what these roads
// project from: the previous session's finish. It therefore includes the
// overnight gap, which on 9/24 was 70% of the day's entire move.
const excursions = [];
for (let i = 1; i < allSessions.length; i++) {
  const prevPx = allPts.filter((q) => dayKey(q.t) === allSessions[i - 1]).map((q) => q.px);
  const dayPx = allPts.filter((q) => dayKey(q.t) === allSessions[i]).map((q) => q.px);
  if (!prevPx.length || !dayPx.length) continue;
  const pc = prevPx[prevPx.length - 1];
  excursions.push(Math.max(Math.abs(Math.max(...dayPx) - pc), Math.abs(Math.min(...dayPx) - pc)));
}
const medianOf = (a) => a.length ? a.slice().sort((x, y) => x - y)[Math.floor(a.length / 2)] : null;
const expectedIntraday = excursions.length ? medianOf(excursions) : spot * 0.006;

// ── the yardstick ───────────────────────────────────────────────────────────
// `expected` was the median of the excursions in the intraday feed, which only
// reaches ~3-5 sessions back. A median over three or four numbers is not a
// yardstick: across the 36 live graded sessions it ran 5.69x from its smallest
// to its largest value (8.05 on 11-03, 28.51 on 11-24, 12.26 on 11-30), and
// REACH is 1.5x it, so what counted as a scoreable level swung with it.
//
// Replayed over those same 36 sessions against the excursion each one actually
// printed (daily bars, same prior-close definition), measuring the yardstick on
// its own accuracy and never on the hit rate:
//
//   window    med abs err   median actual/yardstick   yardstick max/min
//   carried      5.18              0.81                   5.69x
//   5 days       5.82              0.99                   4.51x
//   10 days      3.35              1.03                   2.65x
//   20 days      3.40              1.31                   2.36x
//   60 days      3.43              1.51                   1.30x
//
// 10 wins on error, is the least biased, and the 5-day row is the control that
// says the window length is doing the work rather than the change of data
// source. 20 and 60 are steadier but run too small, and a yardstick that runs
// small blows through REACH more often (15 and 18 sessions, against 11).
//
// Forward-only: every graded entry keeps the `expected` it was built with, so
// no past grade, moveX or bySize bucket moves. Falls back to the intraday
// median if the daily feed is unavailable, because the map has to ship.
const dailyExcursions = (bars, through) => {
  const upto = through ? bars.filter((b) => b.d <= through) : bars;
  const out = [];
  for (let i = 1; i < upto.length; i++) {
    const pc = upto[i - 1].c;
    out.push(Math.max(Math.abs(upto[i].h - pc), Math.abs(upto[i].l - pc)));
  }
  return out;
};
let dailyBars = null;
try {
  dailyBars = await fetchDailyBars(sym);
} catch (err) {
  console.log(`daily bars unavailable (${err.message}); yardstick falls back to the intraday median`);
}
const EXPECT_WINDOW = 10;
const lastFeedSession = allSessions[allSessions.length - 1];
const trailing = dailyBars ? dailyExcursions(dailyBars, lastFeedSession).slice(-EXPECT_WINDOW) : [];
const expectedDaily = trailing.length >= EXPECT_WINDOW ? medianOf(trailing) : null;
const expected = expectedDaily ?? expectedIntraday;
const expectedSources = {
  used: expectedDaily != null ? `daily median ${EXPECT_WINDOW}` : 'intraday median',
  daily10: expectedDaily, intraday: expectedIntraday, window: trailing.length,
};

// ── review every prior day before drawing a new one ─────────────────────────
// Grading is durable: once a session is scored the result is written into its
// ledger entry and never recomputed, because the history feed only reaches back
// ~5 sessions and an old map could not be re-graded later.
const lastSession = allSessions[allSessions.length - 1];
const sessionBars = (day) => allPts.filter((q) => dayKey(q.t) === day).map((q) => q.px);

if (!allPts.length) throw new Error('history feed returned no usable points');
const lastTick = allPts[allPts.length - 1].t;
// sessionClosed is computed below, after the half-day calendar it depends on.

// ── which session is "tomorrow" ─────────────────────────────────────────────
// The map was named off the calendar date of the run, which is only "the next
// session" when the next day happens to be a trading day. On 2026-11-25 that
// labelled the map 2026-11-26, which is Thanksgiving and has no session at all,
// while the book it was drawn from actually applies to Friday the 27th. The
// grader was already right about this (it steps to the next session present in
// the price history, not to the next calendar day), so this only ever mislabels
// what the reader is told. Closures only; the half-day list is the ones that are
// unambiguous (the day after Thanksgiving, and Christmas Eve when it is a
// weekday). Past HOLIDAYS_THROUGH the calendar is stale and the fallback is
// plain weekdays, which is flagged rather than assumed correct.
const HOLIDAYS_THROUGH = '2027-12-31';
const MARKET_CLOSED = new Set([
  '2026-01-01', '2026-01-19', '2026-02-16', '2026-04-03', '2026-05-25',
  '2026-06-19', '2026-07-03', '2026-09-07', '2026-11-26', '2026-12-25',
  '2027-01-01', '2027-01-18', '2027-02-15', '2027-03-26', '2027-05-31',
  '2027-06-18', '2027-07-05', '2027-09-06', '2027-11-25', '2027-12-24',
]);
const MARKET_SHORT = new Set(['2026-11-27', '2026-12-24', '2027-11-26']);
// A session is closed once a tick lands at or after its close: 16:00 ET, or 13:00 ET on a
// half-day. Without the half-day case a 13:00 close read as "still open" until midnight
// (2026-11-27), so the ledger was not written and the poster refused to post.
const closeHourET = MARKET_SHORT.has(lastSession) ? 13 : 16;
const sessionClosed = lastSession < todayET || etParts(lastTick).hour >= closeHourET;
function nextTradingSession(afterISO) {
  const d = new Date(`${afterISO}T12:00:00Z`);
  for (let i = 0; i < 10; i++) {
    d.setUTCDate(d.getUTCDate() + 1);
    const iso = d.toISOString().slice(0, 10);
    const dow = d.getUTCDay();
    if (dow === 0 || dow === 6) continue;
    if (MARKET_CLOSED.has(iso)) continue;
    return iso;
  }
  return null;
}
const nextSession = nextTradingSession(lastSession);
const nextSessionShort = nextSession ? MARKET_SHORT.has(nextSession) : false;
const nextSessionIsTomorrow = (() => {
  const d = new Date(`${lastSession}T12:00:00Z`);
  d.setUTCDate(d.getUTCDate() + 1);
  return nextSession === d.toISOString().slice(0, 10);
})();
const calendarStale = lastSession > HOLIDAYS_THROUGH;
if (calendarStale) console.log(`WARNING: the market calendar only runs to ${HOLIDAYS_THROUGH}; "${nextSession}" is a plain weekday guess`);
if (!nextSessionIsTomorrow) console.log(`next session is ${nextSession}${nextSessionShort ? ' (shortened, 13:00 ET close)' : ''}, not the next calendar day`);
else if (nextSessionShort) console.log(`next session ${nextSession} is shortened (13:00 ET close)`);

// Draw fewer sessions than we measure: the map only references the last one,
// and three sessions gives the candles almost double the width.
const SHOW = parseInt(arg('sessions', '3'), 10);
const keep = new Set(allSessions.slice(-SHOW));
const pts = allPts.filter((q) => keep.has(dayKey(q.t)));
const sessions = allSessions.slice(-SHOW);

function gradeEntry(e, day, bars, opts = {}) {
  const open = bars[0], high = Math.max(...bars), low = Math.min(...bars), close = bars[bars.length - 1];

  // A level price never went near tells you nothing. Counting "never reached the
  // put wall" as a HIT on a quiet day is something a null model with arbitrary
  // round numbers scores just as well. Untested levels stay out of the ratio.
  //
  // Scored on the CLOSE (regraded 2026-10-08). "Rallies stall into long gamma"
  // means dealers sell the rip: 780 on 10/06 was wicked 1.58 through and closed
  // under. Across the first 10 sessions the brakes/ceilings held on the close
  // 5/5 and intraday 1/5. The wick is still reported, it just is not the claim.
  const tol = (e.expected || expected) * 0.25;
  const checks = [];
  const level = (lvl, side, label, kind) => {
    if (lvl == null) return;
    const reached = side === 'low' ? low : high;
    const dist = Math.abs(reached - lvl);
    const wickHeld = side === 'low' ? low >= lvl : high <= lvl;
    const held = side === 'low' ? close >= lvl : close <= lvl;
    const thru = side === 'low' ? lvl - low : high - lvl;
    const cthru = side === 'low' ? lvl - close : close - lvl;
    checks.push({ lvl, side, kind, dist: +dist.toFixed(2), thru: +thru.toFixed(2), cthru: +cthru.toFixed(2), tested: dist <= tol || !wickHeld, ok: held, wickHeld, label });
  };
  // The flip is a ceiling when price is under it and a floor when price is over
  // it. It used to be graded as a ceiling every time, so every night drawn above
  // the flip booked a MISS ("broke 768.1 flip by 13.48") for being above it.
  const spot = e.spot;
  if (e.flip != null) level(e.flip, spot < e.flip ? 'high' : 'low', `${e.flip} flip`, 'flip');
  level(e.cushion, 'low', `${e.cushion} cushion`, 'cushion');
  // The DOWN road's first waypoint was never scored at all, so the number the
  // IF row quotes most often on the downside went untested for a month: on
  // 2026-10-22 the map named a 770 shelf, price closed 763.96, and the grade
  // never looked at it. It is scored now, but only when it is a long-gamma
  // SHELF, where dealers are forced to buy and "it holds" is a real claim.
  // When the same slot is a short-gamma TRAPDOOR the chart's own note says
  // dealers sell into it, which is the put wall's logic, so it is reported and
  // not scored. Entries written before this carry no shelfKind and stay
  // unscored rather than defaulting to the scoreable read.
  if (e.shelfKind === 'shelf') level(e.shelf, 'low', `${e.shelf} shelf`, 'shelf');
  const trapHit = e.shelfKind === 'trapdoor' && e.shelf != null && low <= e.shelf + tol;
  level(e.brake ?? e.battle, 'high', `${e.brake ?? e.battle} brake`, 'brake');
  level(e.gate, 'high', `${e.gate} ceiling`, 'ceiling');
  // The put wall is not scored: the map calls it "a crowd, not a floor", so a
  // close under it is not a miss and a close over it is not a hit. Reported only.
  const wallHit = e.wall != null && low <= e.wall + tol;

  // Which road the session took, read off the map's own first level each way.
  // Reported, never scored: the map lays out all three roads and does not pick.
  // (It used to award a point per session for "not a whipsaw", and defined UP
  // as "high over the flip", which is every day once price is above it.)
  // `accel` belongs in this pool: it is a drawn waypoint on the UP road and the
  // fourth link in the IF row's own trigger chain (brake -> ceiling -> accel ->
  // flip). Leaving it out meant that on a book with no long-gamma strike above
  // spot the pool was empty, upTrig was null and wentUp was false no matter how
  // far price ran. On 2026-11-04 the IF row read "it goes up into 755", price
  // closed 766.82 (+12.47, 1.55 typical days) and the grade said "took the RANGE
  // road". That is not just a wrong label: RANGE is what gates the pin check, so
  // a trend day got the pin scored outside the rule's own stated precondition
  // ("on a day neither road fires, price settles near the pin"). Classification
  // only, and forward only -- the three historical entries this would reclassify
  // (10-19 hit, 10-27 and 11-04 misses) keep the grades they were written with,
  // because regrading them nets +1 on the record and a grade is permanent.
  const ups = [e.flip, e.brake ?? e.battle, e.gate, e.accel].filter((v) => v != null && v > spot);
  const dns = [e.shelf, e.cushion, e.flip, e.wall].filter((v) => v != null && v < spot);
  const upTrig = ups.length ? Math.min(...ups) : null;
  const dnTrig = dns.length ? Math.max(...dns) : null;
  // A road the map put no level on did not "fail to fire": it was never asked.
  // Both flags were false whenever the pool was empty, so the session fell
  // through to RANGE by default -- and RANGE is the gate on the pin check, whose
  // own stated precondition is "on a day neither road fires". On 2026-12-17 the
  // 12-16 map named nothing above spot (gate, brake, accel and cushion all null
  // on a -$4.04B book, the flip 24.87 away and beyond REACH), price ran +22.90
  // from 696.15, and the grade read "took the RANGE road - MISS closed 24.05
  // from the 695 pin": a 2.55-typical-day trend graded against a claim the map
  // never made, and published on the chart as a RANGE day. Same bug class as the
  // 2026-11-04 one above, whose fix added `accel` to the pool but left the
  // empty-pool case untouched. When a road carries no level, fall back to the
  // session's own size against the typical day the map carried in: a full
  // typical day of travel that way is a road that fired. Nothing looks ahead --
  // `e.expected` was fixed the night before. Classification only, and forward
  // only: the one stored entry this would reclassify (2026-12-17, graded RANGE
  // before this shipped) keeps the grade it was written with, because a grade is
  // permanent. 3 of the first 60 graded sessions had an empty up pool and none
  // had an empty down pool, so this is a rare night, not a recalibration.
  const yard = e.expected || expected;
  const wentUp = upTrig != null ? high > upTrig : high - spot >= yard;
  const wentDown = dnTrig != null ? low < dnTrig : spot - low >= yard;
  const computed = wentUp && wentDown ? 'WHIPSAW' : wentUp ? 'UP' : wentDown ? 'DOWN' : 'RANGE';
  // A grade is permanent (SKILL.md), but the LAST CALL panel recomputes the
  // prior session from bars on every run rather than reading the ledger, so a
  // change to this classifier silently rewrote what the chart and the note
  // published for a session already in the record -- and the record page, built
  // from the ledger, would then disagree with the note that linked to it. The
  // empty-pool fallback above hit that on its first night: the stored 2026-12-17
  // grade says RANGE 0/1, and without this the panel would have published UP
  // 0/0 for the same session. A stored v2 branch wins; `--regrade` passes
  // `fresh` because recomputing on new rules is the whole point of that path.
  const branch = !opts.fresh && e.graded?.v === 2 && e.graded.branch ? e.graded.branch : computed;
  const branchOk = branch !== 'WHIPSAW';

  // Baseline: the same number of levels each side, at plain $5 round numbers
  // stepping away from spot, scored by the same rule. A hit rate without this
  // is a number with nothing to compare it to.
  const nUp = checks.filter((c) => c.side === 'high').length;
  const nDn = checks.filter((c) => c.side === 'low').length;
  const nullHits = [], R = 5;
  for (let i = 0; i < nUp; i++) {
    const v = Math.ceil(spot / R) * R + R * i;
    if (high >= v - tol) nullHits.push(close <= v);
  }
  for (let i = 0; i < nDn; i++) {
    const v = Math.floor(spot / R) * R - R * i;
    if (low <= v + tol) nullHits.push(close >= v);
  }

  // The RANGE road's claim: on a day neither road fires, price settles near the
  // pin. Scored only on RANGE days, as "closed within half a typical day of
  // the pin", against the nearest $5 round number to spot by the same rule.
  if (branch === 'RANGE' && e.chartPin != null) {
    const near = tol * 2;
    checks.push({ lvl: e.chartPin, side: 'pin', kind: 'pin', dist: +Math.abs(close - e.chartPin).toFixed(2), thru: 0,
                  tested: true, ok: Math.abs(close - e.chartPin) <= near, wickHeld: true, label: `${e.chartPin} pin` });
    const r5 = Math.round(spot / R) * R;
    nullHits.push(Math.abs(close - r5) <= near);
  }

  const tested = checks.filter((c) => c.tested);
  const untested = checks.filter((c) => !c.tested);
  const verb = (c) => {
    if (c.side === 'pin') return c.ok ? `settled ${c.dist.toFixed(2)} from the ${c.label}` : `MISS closed ${c.dist.toFixed(2)} from the ${c.label}`;
    if (c.ok && !c.wickHeld) return `wicked ${c.thru.toFixed(2)} through ${c.label}, closed ${c.side === 'high' ? 'under' : 'over'}`;
    // A hold has printed its margin since the first version ("held 727 shelf by
    // 1.45") and a pin miss its distance, but a level that broke printed none, so
    // every MISS read the same size. On 2026-12-24 the 740 ceiling was closed
    // through by 0.23 and the 735 brake by 5.23 against a typical day of 8.98,
    // and the row published both as "MISS closed through". That is the 2026-12-23
    // selection effect in the other direction: the only visible numbers were the
    // ones that flattered a level. The distance is measured on the CLOSE, which is
    // what the grade is on -- `dist` is the extreme, and quoting that would
    // overstate every break. Wording only; no grade changes.
    return `${c.ok ? 'held' : 'MISS closed through'} ${c.label} by ${(c.ok ? c.dist : (c.cthru ?? c.dist)).toFixed(2)}`;
  };
  // Reported, never scored, but "tagged" has to stay true: on 2026-11-05 it was the
  // word for a 760 put wall that price closed 26.86 under.
  const reported = (lvl, name) => (close < lvl ? `closed ${(lvl - close).toFixed(2)} under the ${lvl} ${name}` : `tagged the ${lvl} ${name}`);
  // How big the session was, against the typical day the map itself carried
  // into it (e.expected is fixed the night before, so nothing here looks ahead).
  // Reported, never scored. Through 11-11 every level on a >= 1x day closed
  // through, map and $5 alike (0/8 vs 0/8), while the rest ran 14/24 vs 13/25:
  // the headline rate is an average over two different kinds of day.
  const moveX = e.spot != null ? +(Math.abs(close - e.spot) / (e.expected || expected)).toFixed(2) : null;
  return {
    day, open, high, low, close, moveX, branch, branchOk, checks, tested, untested,
    hits: tested.filter((c) => c.ok).length,
    total: tested.length,
    nullHits: nullHits.filter(Boolean).length,
    nullTotal: nullHits.length,
    summary: [
      branch === 'WHIPSAW' ? 'whipsawed both roads' : `took the ${branch} road`,
      ...tested.map(verb),
      trapHit ? reported(e.shelf, 'trapdoor') : '',
      wallHit ? reported(e.wall, 'put wall') : '',
      untested.length ? `${untested.length} level${untested.length > 1 ? 's' : ''} untested` : '',
    ].filter(Boolean).join(' · '),
  };
}

let ledgerDirty = false;
// --regrade: rescore every graded entry under the current rules from daily
// OHLC (Yahoo). The intraday feed only reaches ~5 sessions back, so this is the
// only way to put old entries on new rules. The previous grade is kept as
// graded_v1 so the change is auditable. Used once on 2026-10-08 (v2 rules).
if (argv.includes('--regrade') && !ledgerBroken) {
  const daily = dailyBars ?? await fetchDailyBars(sym);
  for (const e of ledger) {
    if (!e.graded) continue;
    const b = daily.find((x) => x.d > e.madeAfter);
    if (!b || b.d !== e.graded.day) { console.log(`regrade skip ${e.madeAfter}: no matching daily bar`); continue; }
    const g = gradeEntry(e, b.d, [b.o, b.h, b.l, b.c], { fresh: true });
    if (e.graded.v !== 2) e.graded_v1 = e.graded;
    e.graded = { v: 2, day: g.day, branch: g.branch, hits: g.hits, total: g.total,
                 nullHits: g.nullHits, nullTotal: g.nullTotal, close: g.close, moveX: g.moveX,
                 untested: g.untested.length, summary: g.summary,
                 checks: g.tested.map((c) => ({ lvl: c.lvl, side: c.side, kind: c.kind, ok: c.ok })), source: 'daily OHLC regrade' };
    console.log(`regraded ${e.madeAfter} -> ${g.day}: ${g.hits}/${g.total} (null ${g.nullHits}/${g.nullTotal}) | ${g.summary}`);
  }
  ledgerDirty = true;
}

// Backfill: score any prior entry whose session has closed and is still in reach.
if (!ledgerBroken) {
  for (const e of ledger) {
    if (e.graded) continue;
    const i = allSessions.indexOf(e.madeAfter);
    const day = i >= 0 ? allSessions[i + 1] : null;
    if (!day) continue;
    if (day === lastSession && !sessionClosed) continue;
    const bars = sessionBars(day);
    if (!bars.length) continue;
    const g = gradeEntry(e, day, bars);
    e.graded = { v: 2, day: g.day, branch: g.branch, hits: g.hits, total: g.total,
                 nullHits: g.nullHits, nullTotal: g.nullTotal, close: g.close, moveX: g.moveX,
                 untested: g.untested.length, summary: g.summary,
                 checks: g.tested.map((c) => ({ lvl: c.lvl, side: c.side, kind: c.kind, ok: c.ok })) };
    ledgerDirty = true;
  }
}

// A run on a day the market never opened has no new book to read. `madeAfter`
// is the last session in the price feed, so the ledger write would land on the
// entry already published for that same session and silently replace a map a
// note has already quoted, with levels that were never published. 2026-11-26
// (Thanksgiving) was the first of these: the 11-25 entry IS the 11-27 map and
// had already gone out. Fires only when that entry is still ungraded AND was
// written on an earlier evening, so re-running the same night (after shipping
// an improvement, or after a crash) still works.
if (!ledgerBroken) {
  const newest = ledger[ledger.length - 1];
  if (newest && newest.madeAfter === lastSession && !newest.graded
      && newest.asOf && etParts(new Date(newest.asOf)).date < todayET) {
    if (ledgerDirty) {
      writeFileSync(`${LEDGER}.bak`, JSON.stringify(JSON.parse(readFileSync(`${LEDGER}`, 'utf8')), null, 2) + '\n');
      writeFileSync(LEDGER, JSON.stringify(ledger.slice(-120), null, 2) + '\n');
      console.log('wrote backfilled grades only');
    }
    console.log(`no session on ${todayET}: the newest map (made after ${lastSession}, covering ${nextSession}) is already published and still ungraded. Rebuilding it would overwrite a map that has shipped, so this run stops here. Nothing to post.`);
    process.exit(0);
  }
}

// The running record. Not published until there are enough sessions for it to
// mean anything: a one-session "4/4" is a number, not a track record.
const MIN_GRADED = 10;
// Two rates printed side by side invite the reader to subtract them, and the
// first night this record published, 11/15 against the baseline's 9/16 looked
// like a 17-point edge. At 15 levels it is not one. Fisher's exact test, two
// tailed, on the 2x2 of hits and misses, so the note can say how often a gap
// that size turns up by chance instead of letting the subtraction speak.
const lnF = (n) => { let s = 0; for (let i = 2; i <= n; i++) s += Math.log(i); return s; };
const tableP = (a, b, c, d) =>
  Math.exp(lnF(a + b) + lnF(c + d) + lnF(a + c) + lnF(b + d) - lnF(a + b + c + d) - lnF(a) - lnF(b) - lnF(c) - lnF(d));
function fisherTwoTailed(a, b, c, d) {
  const n = a + b + c + d, r1 = a + b, c1 = a + c;
  if (!n || !r1 || !c1 || r1 === n || c1 === n) return 1;
  const obs = tableP(a, b, c, d);
  let tot = 0;
  for (let x = Math.max(0, c1 - (n - r1)); x <= Math.min(r1, c1); x++) {
    const pr = tableP(x, r1 - x, c1 - x, n - r1 - c1 + x);
    if (pr <= obs * (1 + 1e-9)) tot += pr;
  }
  return Math.min(1, tot);
}

// The day the v2 grading went live and the public record started over.
const RECORD_RESTART = '2026-10-08';
// Only sessions graded LIVE under the v2 rules count toward the public record.
// The 10 sessions before 2026-10-08 were regraded after the fact, under rules
// chosen while looking at them (close-grading came from seeing the brakes hold
// on the close). Scoring rules on the data that shaped them is in-sample, so
// those stay in the ledger as history and the public clock restarts.
// Which named level a stored check was. Written onto every check from
// 2026-10-29; entries graded before that have only the price, so the type is
// recovered by matching it back against the map that named it. Falls back to
// the side rather than guessing, so a level that cannot be identified is
// counted somewhere honest instead of being attributed to the wrong type.
const checkKind = (e, c) => {
  if (c.kind) return c.kind;
  if (c.side === 'pin') return 'pin';
  if (e.flip === c.lvl) return 'flip';
  if (e.shelf === c.lvl) return 'shelf';
  if ((e.brake ?? e.battle) === c.lvl) return 'brake';
  if (e.gate === c.lvl) return 'ceiling';
  if (e.cushion === c.lvl) return 'cushion';
  return c.side === 'low' ? 'other floor' : 'other ceiling';
};
// Which of a map's levels the grader will actually check, read off the entry
// the same way `gradeEntry` reads it: flip, cushion, a long-gamma SHELF, brake
// and ceiling are claims; the accelerant, the put wall and a trapdoor are
// reported and never scored, and anything beyond REACH is already null here.
// `chartPin` is conditional: it is only scored if the session grades RANGE, so
// it is kept separate rather than counted as a level the map is committing to.
// Verified against the whole ledger: hard.length equals graded.total +
// graded.untested minus the pin check on all 37 entries. Reporting only.
const scoreableOf = (e) => ({
  hard: [
    e.flip != null ? { lvl: e.flip, kind: 'flip' } : null,
    e.cushion != null ? { lvl: e.cushion, kind: 'cushion' } : null,
    e.shelfKind === 'shelf' && e.shelf != null ? { lvl: e.shelf, kind: 'shelf' } : null,
    (e.brake ?? e.battle) != null ? { lvl: e.brake ?? e.battle, kind: 'brake' } : null,
    e.gate != null ? { lvl: e.gate, kind: 'ceiling' } : null,
  ].filter(Boolean),
  soft: e.chartPin != null ? [{ lvl: e.chartPin, kind: 'pin' }] : [],
});
// Which level each road's IF row quoted, and whether the grader scores that
// kind. Hoisted out of `record` so the up side, the down side and the
// both-at-once count below read the entry exactly the same way instead of
// three near-copies drifting apart.
// Down trigger order: shelf -> cushion -> put wall. A trapdoor and a put wall
// are short-gamma strikes SKILL.md is explicit are crowds, not floors, so they
// are reported and never scored. `shelfKind` only exists from 2026-10-22, so an
// older entry with a non-null shelf carries no kind and is skipped, never guessed.
const downPick = (e) => {
  if (!(e.shelf == null || e.shelfKind != null)) return null;
  return { scored: e.shelfKind === 'shelf' || (e.shelf == null && e.cushion != null) };
};
// Up trigger order: brake -> ceiling -> accelerant -> flip. `beyond` carries the
// reach-dropped brake, gate and flip, so the kind the road led with is
// recoverable for every entry.
const upPick = (e) => {
  const b = e.beyond || {};
  const brakeV = e.brake ?? b.brake, gateV = e.gate ?? b.gate, flipV = e.flip ?? b.flip;
  if (brakeV != null) return { kind: 'brake', scored: e.brake != null };
  if (gateV != null) return { kind: 'ceiling', scored: e.gate != null };
  if (e.accel != null) return { kind: 'accelerant', scored: false };
  if (flipV != null) return { kind: 'flip', scored: e.flip != null };
  return { kind: null, scored: false };
};
const gradedAll = ledger.filter((e) => e.graded && e.graded.v === 2 && !e.graded.source);
const inSample = ledger.filter((e) => e.graded && e.graded.source);
const record = {
  inSample: { sessions: inSample.length, hits: inSample.reduce((a, e) => a + e.graded.hits, 0), total: inSample.reduce((a, e) => a + e.graded.total, 0),
              nullHits: inSample.reduce((a, e) => a + (e.graded.nullHits ?? 0), 0), nullTotal: inSample.reduce((a, e) => a + (e.graded.nullTotal ?? 0), 0) },
  // Gamma levels that are NOT $5 round numbers. On SPY most brakes are round
  // strikes, so the round-number baseline cannot separate them from gamma;
  // this split can. Reported, not published, until it has a sample.
  nonRound: (() => {
    const cs = gradedAll.flatMap((e) => e.graded.checks || []).filter((c) => c.side !== 'pin' && c.lvl % 5 !== 0);
    return { hits: cs.filter((c) => c.ok).length, total: cs.length };
  })(),
  // The record split by which KIND of level was scored. The headline rate is
  // an average over level types that behave nothing alike, and it hides the
  // one that matters: through 16 live sessions the gamma flip is the most
  // frequently scored level on the board and the worst performing one, while
  // the brakes and ceilings it is averaged with hold most of the time. A level
  // type that misses repeatedly is a modelling problem, not bad luck, so it
  // gets counted every night instead of being noticed by hand. Reported, never
  // published as a rate: ten levels is not a sample.
  byLevel: (() => {
    const by = {};
    for (const e of gradedAll) {
      for (const c of e.graded.checks || []) {
        const k = checkKind(e, c);
        (by[k] ??= { hits: 0, total: 0 });
        by[k].total++;
        if (c.ok) by[k].hits++;
      }
    }
    return Object.fromEntries(Object.entries(by).sort((a, b) => b[1].total - a[1].total));
  })(),
  // Sessions the map graded but where it named NOTHING it was willing to score:
  // every level was null, out of reach, or a kind that is reported and never
  // scored (put wall, accelerant, trapdoor). The hit rate cannot see these
  // nights. It is an average over the sessions that produced a scoreable level,
  // not over the sessions the map ran, so "14/29 across 22 sessions" reads as 22
  // sessions of evidence when it is 16. Through 2026-11-06, 6 of 22 live
  // sessions scored nothing and five of those six walked the DOWN road, which is
  // a selection problem the rate is structurally blind to. Counted every night
  // so it sits next to the rate instead of being found by hand.
  blank: gradedAll.filter((e) => e.graded.total === 0).length,
  // Two different things produce a blank, and the note called all six "named
  // nothing" when only 2 of them were. A level price never got near is a level
  // the map was willing to be graded on; a reported-only book is not.
  blankOutOfReach: gradedAll.filter((e) => e.graded.total === 0 && e.graded.untested > 0).length,
  blankNothing: gradedAll.filter((e) => e.graded.total === 0 && !e.graded.untested).length,
  // Which road the blank sessions walked. The count above says how much of the
  // record is missing; this says whether what is missing is random. It has been
  // re-derived by hand every time the selection problem comes up (five of six
  // DOWN through 11-06), which is exactly the kind of number that should be
  // computed every night instead. Reported, never scored.
  blankByBranch: (() => {
    const by = {};
    for (const e of gradedAll) if (e.graded.total === 0) by[e.graded.branch || 'unknown'] = (by[e.graded.branch || 'unknown'] || 0) + 1;
    return Object.fromEntries(Object.entries(by).sort((a, b) => b[1] - a[1]));
  })(),
  // The denominator `blankByBranch` has never carried. "16 of the blanks walked
  // the DOWN road" is unreadable on its own: it is a lot if there were 26 DOWN
  // sessions and nothing at all if there were 45. Through 2026-12-15, 16 of the
  // 26 DOWN sessions scored nothing against 5 of the other 22, which is the
  // actual selection statement -- the rate under-samples down days specifically,
  // not blank days generally. Every graded session's branch, so the note can
  // print the share rather than the count. Reported, never scored.
  sessionsByBranch: (() => {
    const by = {};
    for (const e of gradedAll) by[e.graded.branch || 'unknown'] = (by[e.graded.branch || 'unknown'] || 0) + 1;
    return Object.fromEntries(Object.entries(by).sort((a, b) => b[1] - a[1]));
  })(),
  // How often the number the DOWN road quotes is one the grader never checks.
  // The down trigger falls shelf -> cushion -> put wall; a trapdoor and a put
  // wall are reported, never scored, so the IF row quotes them without the
  // record ever testing them. Only entries whose kind is determinable count:
  // `shelfKind` was added 2026-10-22 and before that a non-null shelf carries no
  // kind, so those nights are skipped rather than guessed at. Reported only.
  downMarker: (() => {
    const known = gradedAll.filter((e) => downPick(e));
    if (!known.length) return null;
    return { known: known.length, marker: known.filter((e) => !downPick(e).scored).length };
  })(),
  // The mirror of downMarker on the UP road. The up trigger falls
  // brake -> ceiling -> accelerant -> flip; the accelerant is reported and never
  // scored, and a level beyond REACH is already null in the entry. Rebuilt from
  // the stored entry rather than remembered: `beyond` carries the reach-dropped
  // brake, gate and flip, so the kind the road led with is recoverable for every
  // entry and none are skipped. Reported only.
  upMarker: (() => {
    if (!gradedAll.length) return null;
    const picks = gradedAll.map(upPick);
    return { known: picks.length, marker: picks.filter((p) => !p.scored).length,
             accel: picks.filter((p) => p.kind === 'accelerant').length };
  })(),
  // The two markers above, asked as one question (candidate logged 2026-11-25).
  // Each road on its own has quoted an unscoreable level on most nights; the
  // sharper number is how often BOTH did at once, because on those sessions
  // every level a reader is told to act on is one the record never tests and
  // the whole grade rests on the flip and the RANGE pin. Counted only over
  // entries where the down kind is on record, so it shares downMarker's
  // denominator rather than inventing a wider one. Reported, never scored.
  bothMarker: (() => {
    const known = gradedAll.filter((e) => downPick(e));
    if (!known.length) return null;
    return { known: known.length,
             marker: known.filter((e) => !downPick(e).scored && !upPick(e).scored).length };
  })(),
  // The other half of the same question: blanks have all come off books that were
  // deeply negative overall. `netGEX` was never stored on a ledger entry, so this
  // can only count nights from 2026-11-11 forward and is null until there are any.
  // Not back-filled: the book is not recoverable from a past entry.
  blankByGamma: (() => {
    const seen = gradedAll.filter((e) => typeof e.netGEX === 'number');
    if (!seen.length) return null;
    const blank = seen.filter((e) => e.graded.total === 0);
    return { known: seen.length, blank: blank.length, blankNegative: blank.filter((e) => e.netGEX < 0).length };
  })(),
  // The blank question asked BEFORE the session instead of after it. Every
  // blank so far has been read off the grade, which is hindsight; how many
  // levels a map is putting on the record is knowable the night it is drawn
  // (`scoreableOf`). Through 2026-11-13: 11 of the 27 live sessions went in
  // with one scoreable level or none and 4 of them scored nothing, against 2
  // of the 16 that went in with two or more. Reported, never scored, and
  // fully derivable from entries already written, so nothing is back-filled.
  goingIn: (() => {
    const n = (e) => scoreableOf(e).hard.length;
    const tally = (es) => ({ sessions: es.length, blank: es.filter((e) => e.graded.total === 0).length });
    return { none: tally(gradedAll.filter((e) => n(e) === 0)),
             thin: tally(gradedAll.filter((e) => n(e) <= 1)),
             rest: tally(gradedAll.filter((e) => n(e) > 1)) };
  })(),
  // How many scoreable levels the book NAMES, split by the sign of netGEX on
  // the night it was drawn. This is the long-running "negative books commit
  // nothing" observation turned into a count instead of an anecdote, asked for
  // on 2026-11-29 and again on 12-20. It reads `netGEX`, so like blankByGamma
  // it only covers entries from 2026-11-11 forward and is null before any.
  // Not back-filled: the book is not recoverable from an older entry.
  // `levels` is the total of `scoreableOf(e).hard.length`, `thin` is the count
  // that went in with one level or none, `blank` the count that then graded 0.
  // Reporting only. It is a statement about what the map SAYS, not about
  // whether it is right, so it must never be folded into a published rate.
  scoreableByGamma: (() => {
    const n = (e) => scoreableOf(e).hard.length;
    const seen = gradedAll.filter((e) => typeof e.netGEX === 'number');
    if (!seen.length) return null;
    const tally = (es) => ({ sessions: es.length, levels: es.reduce((a, e) => a + n(e), 0),
      thin: es.filter((e) => n(e) <= 1).length, blank: es.filter((e) => e.graded.total === 0).length });
    return { negative: tally(seen.filter((e) => e.netGEX < 0)), positive: tally(seen.filter((e) => e.netGEX >= 0)) };
  })(),
  // The record split by the size of the day (graded.moveX, see gradeEntry).
  // A level map is a claim about normal days; this says how it does on them
  // and on the days that move a typical day or more. Reported, never published.
  bySize: (() => {
    const tally = (es) => ({ sessions: es.length,
      hits: es.reduce((a, e) => a + e.graded.hits, 0), total: es.reduce((a, e) => a + e.graded.total, 0),
      nullHits: es.reduce((a, e) => a + (e.graded.nullHits ?? 0), 0), nullTotal: es.reduce((a, e) => a + (e.graded.nullTotal ?? 0), 0),
      blank: es.filter((e) => e.graded.total === 0).length });
    const sized = gradedAll.filter((e) => e.graded.moveX != null);
    return { big: tally(sized.filter((e) => e.graded.moveX >= 1)), normal: tally(sized.filter((e) => e.graded.moveX < 1)),
             unsized: gradedAll.length - sized.length };
  })(),
  // Tested checks split by which side of the flip the book closed on the night
  // before (spot over the flip = dealers long gamma) and by side. The theory
  // says ceilings hold in a long-gamma book and the floor that matters there is
  // the flip itself; through 11-11 long-gamma ceilings were 2/2 and its floors
  // 3/12, and all three long-gamma trend days went DOWN through the flip.
  byRegime: (() => {
    const by = {};
    for (const e of gradedAll) {
      if (e.flip == null) continue;
      const reg = e.spot > e.flip ? 'long' : 'short';
      for (const c of e.graded.checks || []) {
        if (c.side === 'pin') continue;
        const k = `${reg} ${c.side === 'high' ? 'ceiling' : 'floor'}`;
        (by[k] ??= { hits: 0, total: 0 });
        by[k].total++;
        if (c.ok) by[k].hits++;
      }
    }
    return by;
  })(),
  sessions: gradedAll.length,
  hits: gradedAll.reduce((a, e) => a + e.graded.hits, 0),
  total: gradedAll.reduce((a, e) => a + e.graded.total, 0),
  nullHits: gradedAll.reduce((a, e) => a + (e.graded.nullHits ?? 0), 0),
  nullTotal: gradedAll.reduce((a, e) => a + (e.graded.nullTotal ?? 0), 0),
  // Every graded entry must be on the v2 rules before the record is claimable;
  // mixing the old flip-side bug into a published rate would be worse than none.
  publishable: gradedAll.length >= MIN_GRADED,
  minSessions: MIN_GRADED,
  // The note has to say the clock restarted, not just count from it: "1 session
  // graded" read as a brand-new map when it had run nightly for two weeks.
  firstMap: ledger.map((e) => e.madeAfter).sort()[0] || null,
  restartedOn: RECORD_RESTART,
};
// How often chance alone produces a gap this big between the map and its $5
// round-number baseline, level by level. Kept in the sidecar as a diagnostic; the
// note prints the session count in record.paired instead.
record.edge = (() => {
  const a = record.hits, b = record.total - record.hits;
  const c = record.nullHits, d = record.nullTotal - record.nullHits;
  if (record.total < 1 || record.nullTotal < 1) return null;
  const p = fisherTwoTailed(a, b, c, d);
  return { p: +p.toFixed(4), inNoise: p >= 0.05, mapRate: +(a / record.total).toFixed(3), nullRate: +(c / record.nullTotal).toFixed(3) };
})();

// The same comparison counted by session. Fisher above treats every level as its
// own test, but levels on the same day share one market move: 11/05 was 3 misses
// on each side from a single 4.4% drop. A reader asked for this on 2026-11-08 and
// it turned 29 levels into 4 sessions that actually separate the two. Each row is
// one session; the sign test ignores ties and asks only who did better. This is
// the number the note prints, and the table behind it is public.
record.paired = (() => {
  const rows = gradedAll.map((e) => {
    const g = e.graded, mh = g.hits, mt = g.total, rh = g.nullHits ?? 0, rt = g.nullTotal ?? 0;
    const cmp = mt && rt ? mh * rt - rh * mt : null;
    return { day: g.day, branch: g.branch, mapHits: mh, mapTotal: mt, roundHits: rh, roundTotal: rt,
             better: cmp == null ? null : cmp > 0 ? 'map' : cmp < 0 ? 'round' : 'tie',
             mapBlank: mt ? null : g.untested > 0 ? 'out of reach' : 'nothing scoreable' };
  });
  const scored = rows.filter((r) => r.better);
  const mapBetter = scored.filter((r) => r.better === 'map').length;
  const roundBetter = scored.filter((r) => r.better === 'round').length;
  const n = mapBetter + roundBetter;
  let tail = 0, ways = 1;
  for (let i = 0; i <= Math.min(mapBetter, roundBetter); i++) { tail += ways; ways = (ways * (n - i)) / (i + 1); }
  const p = n ? Math.min(1, (2 * tail) / 2 ** n) : 1;
  return { rows, both: scored.length, mapBetter, roundBetter, tied: scored.length - n,
           roundOnly: rows.filter((r) => !r.mapTotal && r.roundTotal).length,
           neither: rows.filter((r) => !r.mapTotal && !r.roundTotal).length,
           p: +p.toFixed(4), inNoise: p >= 0.05 };
})();

// The flip's own live record: tested flip checks only, same rows the headline
// ratio uses. Logged 2026-10-29 at 4/9 with every miss "closed through the flip".
const flipRecord = (() => {
  let hits = 0, total = 0;
  for (const e of gradedAll) {
    if (e.flip == null) continue;
    const c = (e.graded.checks || []).find((x) => x.side !== 'pin' && Math.abs(x.lvl - e.flip) < 0.006);
    if (c) { total++; if (c.ok) hits++; }
  }
  return { hits, total };
})();
// RULE: the flip does not lead the IF row (it is context, not the trigger a
// reader acts on) when either
//   (1) it sits within 0.04% of spot (flipOnPrice): it has no information and
//       "up through the flip" would be a statement about one tick; or
//   (2) it has missed more than it has hit in the live record, once at least
//       FLIP_MIN_TESTED levels are on the clock (so one bad night cannot flip it).
// It is still drawn as a waypoint and still graded. This changes what the IF row
// quotes, never what is scored.
const FLIP_MIN_TESTED = 5;
const flipLosing = flipRecord.total >= FLIP_MIN_TESTED && flipRecord.total - flipRecord.hits > flipRecord.hits;
const flipLeadOK = !flipOnPrice && !flipLosing;

// The panel still shows yesterday, because that is reporting, not a claim.
const priorSession = allSessions[allSessions.length - 2];
const prev = ledgerBroken ? null : ledger.find((e) => e.madeAfter === priorSession);
let report = null;
if (prev) {
  const bars = sessionBars(lastSession);
  if (bars.length) report = { ...gradeEntry(prev, lastSession, bars), partial: !sessionClosed, prev,
    levels: [prev.shelf, prev.cushion, prev.wall, prev.flip, prev.battle, prev.brake, prev.gate]
      .filter((v) => v != null) };
}

// ── candles ─────────────────────────────────────────────────────────────────
// The history feed is a 1-minute spot sample, not a bar feed, so the candles are
// aggregated here: open/high/low/close of each bucket's samples. Bucket size is
// chosen so a body never gets thinner than a few pixels.
function buildCandles(minutes) {
  const out = [];
  let cur = null;
  pts.forEach((q, i) => {
    const day = dayKey(q.t);
    const slot = Math.floor((q.t.getUTCHours() * 60 + q.t.getUTCMinutes()) / minutes);
    if (!cur || cur.day !== day || cur.slot !== slot) {
      cur = { day, slot, i0: i, i1: i, o: q.px, h: q.px, l: q.px, c: q.px };
      out.push(cur);
    }
    cur.i1 = i;
    cur.h = Math.max(cur.h, q.px);
    cur.l = Math.min(cur.l, q.px);
    cur.c = q.px;
  });
  return out;
}

// ── geometry ────────────────────────────────────────────────────────────────
const W = 1600, H = 950;
const PAD_L = 64, PAD_R = 40, PAD_T = 116;
const PLOT_H = 600;
const PLOT_W = W - PAD_L - PAD_R;
const PAST_W = Math.round(PLOT_W * 0.42);          // the drive so far
const FWD_X = PAD_L + PAST_W;                       // tomorrow starts here
// rough width of a mono string, used wherever one piece of text has to be kept
// clear of another. Defined here because both the history markers and the
// right-hand gutter measure with it.
const textW = (s_, px) => String(s_).length * px * 0.62;
// Right-hand gutter text (the last waypoint's tag and note on each road) used to
// be allowed to run all the way to W - PAD_R, which is the panel border itself.
// Measured on the 2026-12-09 map: the UP road's note ended 19px short of the
// border and read as clipped at 1x purely because there was no visible margin,
// and that had been logged on 12-06 and 12-07 as looking clipped. The regime
// captions have always inset themselves by 10; this is the same idea applied to
// the text that actually reaches the edge, reserved in BOTH places that decide
// gutter width (the road's own length, and the width a note is wrapped to) so
// widening it moves the road in rather than forcing an extra wrapped line.
const GUT_PAD = 14;
// A waypoint note is a sentence, and the gutter it is drawn into is capped so the
// roads cannot be squeezed to nothing on a wordy night. The note was measured for
// the gutter but then drawn at whatever length it happened to be, so when the cap
// bit, the sentence ran off the right edge of the canvas: on 2026-11-03 the UP
// road ended "short gamma, so it c" with the rest outside the image. The note is
// now wrapped to the width that actually exists.
const wrapNote = (s_, px, maxW, maxLines = 2) => {
  const str = String(s_);
  if (!str || textW(str, px) <= maxW) return [str];
  const lines = [];
  let cur = '';
  for (const word of str.split(' ')) {
    const next = cur ? `${cur} ${word}` : word;
    if (cur && textW(next, px) > maxW) { lines.push(cur); cur = word; } else cur = next;
  }
  if (cur) lines.push(cur);
  // a line ending on the separator reads as a dropped word; carry it down
  for (let i = 0; i < lines.length - 1; i++) {
    if (lines[i].endsWith(' \u00b7')) {
      lines[i] = lines[i].slice(0, -2);
      lines[i + 1] = `\u00b7 ${lines[i + 1]}`;
    }
  }
  if (lines.length <= maxLines) return lines;
  const keep = lines.slice(0, maxLines);
  let tail = keep[maxLines - 1];
  while (tail && textW(`${tail}\u2026`, px) > maxW) tail = tail.slice(0, -1);
  keep[maxLines - 1] = `${tail.trimEnd()}\u2026`;
  return keep;
};
const FWD_W = PLOT_W - PAST_W;

// Every price the chart is going to draw a dot at, so the frame is guaranteed to
// contain the roads. `lo`/`hi` are the STRIKE band (spot +/- BAND), and the flip
// is not a strike: it is simulated off the whole book and can sit outside it. On
// 2026-11-25 the flip was 733.94 against a band top of 728.64, so the UP road's
// endpoint dot and its label were painted above the plot frame, over the header.
// Waypoints are drawn whether or not they are in reach (dimmed past REACH), so
// the domain has to follow the same rule rather than the scoreable band.
const drawnLevels = [
  flip, pin,
  gate?.strike, brake?.strike, accel?.strike,
  floor?.strike, shelfLvl?.strike, cushion?.strike,
  pocket ? (pocket.lo + pocket.hi) / 2 : null,
].filter((v) => v != null && Number.isFinite(v));
const yRaw = [lo, hi, ...pts.map((p) => p.px), ...drawnLevels];
const ySpan = Math.max(...yRaw) - Math.min(...yRaw);
// Waypoint labels hang below their dot, so the bottom needs more room than the
// top or the furthest road gets its caption sliced off by the frame.
const yLo = Math.min(...yRaw) - ySpan * 0.06;
const yHi = Math.max(...yRaw) + ySpan * 0.03;
const Y = (px) => PAD_T + PLOT_H - ((px - yLo) / (yHi - yLo)) * PLOT_H;
const X = (i) => PAD_L + (pts.length > 1 ? i / (pts.length - 1) : 0.5) * PAST_W;

const esc = (s) => String(s).replace(/[&<>]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;' }[c]));

// ── the three roads ─────────────────────────────────────────────────────────
// One shared price axis, three branches out of spot. A waypoint is a price the
// tape has to deal with; its note says what the book does to price THERE, which
// is the whole point -- the same level behaves differently depending on which
// way you arrived at it.
// The ELSE band is the gap between the two IF triggers, so the three roads are
// exhaustive: every price tomorrow falls into exactly one of them. It used to be
// built from the pin and the flip alone, and on 2026-10-13 that printed "it holds
// between 776 and 777" with spot at 778.10 -- the branch a reader lands in by
// default excluded the price the map was drawn from. The triggers are the same
// numbers the IF rows quote (brake/ceiling above, shelf below), and `above`/
// `below` are strict, so the band always contains spot; the clamp is belt and
// braces for the no-level fallbacks.
// Mirror of the DOWN chain below: fall through to the next level the road
// actually names instead of to nothing. brake -> ceiling stays first because
// those are the levels a reader acts on and SKILL.md is explicit that the flip
// is context, not the trigger. accel and the flip are only reached when the book
// has no long-gamma strike above spot at all -- and with brake and gate both
// null, upTrigger used to be null, so rangeHi collapsed to ceil(spot): the ELSE
// band topped out a cent over the current price and the IF row read "it goes
// higher" with no number. That is the same bug the DOWN side had on 2026-10-14.
// Tonight's book (brake null, accel null, gate 780) was one missing strike away
// from printing it.
// RULE (generalised 2026-12-13): the demotion the flip has had since 2026-10-29
// -- more misses than hits once at least FLIP_MIN_TESTED are on the clock, so it
// stops LEADING the IF row -- now applies to every level type the grader scores,
// read off `record.byLevel`. It was hard-coded to the flip because the flip was
// the only type with a losing row; `shelf` is now 0/3 and two tested levels away
// from the same state, and a rule that fires for one level type and not another
// is a rule nobody can predict. Demotion moves the trigger down the chain to the
// next level the road names. It changes what the IF row quotes and where the ELSE
// band edge sits, never what is drawn and never what is scored: the grader reads
// e.brake / e.gate / e.shelf / e.cushion directly and the waypoint is still on the
// chart. Level types the grader never scores (accelerant, trapdoor, put wall)
// carry no row, so they are never demoted -- there is no record to demote them on.
const LEVEL_MIN_TESTED = FLIP_MIN_TESTED;
const levelLeadOK = (kind) => {
  const r = kind ? record.byLevel[kind] : null;
  if (!r || r.total < LEVEL_MIN_TESTED) return true;
  return r.total - r.hits <= r.hits;
};
const leadDemoted = ['brake', 'ceiling', 'shelf', 'cushion'].filter((k) => !levelLeadOK(k));
// RULE (2026-12-21): demotion is supposed to move the trigger DOWN the chain to
// the next level the road names. When the chain has no next link it deleted the
// trigger instead, and that is strictly worse than quoting a losing level. On
// the 2026-12-21 book (ceiling 2/5 and shelf 2/5, both demoted, no brake, no
// accelerant, no cushion, no put wall, flip 14.70 under spot) BOTH chains
// emptied: the UP row fell through to a bare "IF it goes higher" with no number
// in it at all, the DOWN trigger fell back to Math.floor(spot) = 731 against a
// 731.48 close, and the ELSE band collapsed to 731-732, 1.00 wide against a
// typical day of 9.31. The map was drawn around a 730 shelf and a 733 ceiling
// and quoted neither. A demoted level still sets the branch edge; what demotion
// takes away is the ASSERTION, so the rule prose below quotes that level's live
// record instead of saying it holds. Grading is untouched -- it reads
// e.brake / e.gate / e.shelf / e.cushion directly, never these triggers.
const PLURAL = { brake: 'brakes', ceiling: 'ceilings', shelf: 'shelves', cushion: 'cushions' };
const demotedTail = (kind) => {
  const r = record.byLevel[kind];
  return r && r.total
    ? ` ${PLURAL[kind] || kind} have held ${r.hits} of ${r.total} tested, so that is the edge, not a claim.`
    : '';
};
// RULE (2026-12-22): demotion reached the level that LEADS an IF row but not the
// one that ENDS it. On tonight's book the brake led the UP row (6 of 9 tested) and
// the same sentence closed "ceiling 734." flat, while `ceiling` sat at 2 of 5 and
// was in `leadDemoted`. One sentence, two levels, and only the leading one carried
// its record: the reader was handed the weaker number as the harder claim. The tail
// now carries the same demotion in a SHORT form -- the long "so that is the edge,
// not a claim" clause is already printed once per demoted lead, and a second copy
// inside the same row reads as filler (candidate logged 2026-12-21). Caption and
// sidecar only: the grader reads e.gate directly and never this string, and the
// waypoint, the drawn road and the ELSE band edge are all unchanged.
const demotedTailShort = (kind) => {
  const r = record.byLevel[kind];
  return !levelLeadOK(kind) && r && r.total ? `, held ${r.hits} of ${r.total} tested` : '';
};
// RULE (2026-12-23): the record reached the caption only through demotion, so a
// number appeared next to a level EXACTLY when that level was losing and never
// when it was winning. On the 12-23 book the UP row read "stalls at 735: it can
// wick over, it tends to close under. ceiling 740, held 2 of 6 tested." The
// ceiling carried its 2/6 because it was demoted; the brake asserted the stall
// flat on a 6-of-10 record the reader could not see. That is a selection effect
// inside the caption itself: the only visible records are the bad ones, which
// reads as if the unlabelled levels were the sure ones. A level that LEADS a row
// and has at least LEVEL_MIN_TESTED grades behind it now prints that record too,
// in the same short form. Caption and sidecar only -- the grader reads
// e.brake / e.gate / e.shelf / e.cushion directly and never these strings, and
// the waypoints, the drawn roads and the ELSE band edges are unchanged.
const leadRecord = (kind) => {
  const r = record.byLevel[kind];
  return levelLeadOK(kind) && r && r.total >= LEVEL_MIN_TESTED
    ? ` (held ${r.hits} of ${r.total} tested)` : '';
};
// The ELSE row has no trigger, so a demoted pin cannot "set the edge" the way a
// demoted brake or shelf does -- the band edges come from the two IF triggers.
// What demotion takes from the pin is the same thing it takes from the others:
// the assertion. `pin` is at 4 of 8 tested and one miss from demoting, so the
// wording is settled now rather than at the moment it flips.
const pinDemotedTail = () => {
  const r = record.byLevel.pin;
  return !levelLeadOK('pin') && r && r.total
    ? ` pins have held ${r.hits} of ${r.total} tested, so that is where it points, not a claim.`
    : '';
};
const upLead = (levelLeadOK('brake') ? brake : null) || (levelLeadOK('ceiling') ? gate : null) || accel || null;
const upDemotedLead = upLead == null ? (brake || gate || null) : null;
const upShown = upLead || upDemotedLead;
const upTrigger = upShown ? upShown.strike : flipLeadOK && flip > spot ? Number(flip.toFixed(2)) : null;
// The DOWN trigger is the first level below spot that the road actually names:
// the shelf, else the thin cushion, else the put wall. It used to fall back to
// Math.floor(spot) whenever no shelf was readable, and on 2026-10-14 that printed
// "IF it goes below 778" with spot at 778.01 -- a branch that fires on a one-cent
// move, and an ELSE band ("holds between 778 and 780") that contained spot only by
// that cent. Mirrors the UP side, which falls brake -> ceiling. Grading never reads
// these triggers (it scores e.shelf/e.cushion/e.brake directly), so this is a
// caption and band change only.
// A trapdoor (short gamma) is reported and never scored, so it keeps the lead
// regardless: only the long-gamma shelf has a record to be demoted on.
const downLead = (shelfLvl && (shelfLvl.netGex < 0 || levelLeadOK('shelf')) ? shelfLvl : null)
  || (levelLeadOK('cushion') ? cushion : null) || floor || null;
// Mirror of the UP fallback above: a demoted shelf or cushion is still the first
// level under spot, and quoting it beats falling back to Math.floor(spot), which
// is just the close rounded and fires on the open.
const downDemotedLead = downLead == null ? (shelfLvl || cushion || null) : null;
const downShown = downLead || downDemotedLead;
const downTrigger = downShown ? downShown.strike : Math.floor(spot);
const rangeHi = Math.max(upTrigger ?? Math.ceil(flipLeadOK ? Math.max(pin, flip) : pin), Math.ceil(spot));
const rangeLo = Math.min(downTrigger, Math.floor(spot));

// How far each IF trigger sits from the close, measured against a typical day.
// The three roads are exhaustive, but that says nothing about whether they are
// comparable: when a trigger is a rounding error away from spot, that road has
// already fired at the bell and the ELSE band is not a branch a reader waits on.
// On 2026-10-18 the down trigger (763) sat 0.23 under a 763.23 close with a
// typical day of 11.01, and the quiet range was 4 points wide. The chart already
// says so when the FLIP sits on price; this is the same disclosure for the two
// roads a reader actually acts on. Caption and sidecar only -- grading reads the
// named levels (e.shelf/e.cushion/e.brake/e.gate), never these triggers.
const NEAR_TRIGGER = 0.15; // of a typical day
const NARROW_BAND = 0.5; //  of a typical day
const gapUp = upTrigger != null ? +(upTrigger - spot).toFixed(2) : null;
const gapDown = downTrigger != null ? +(spot - downTrigger).toFixed(2) : null;
const bandWidth = +(rangeHi - rangeLo).toFixed(2);
// RULE (2026-12-29): the ELSE row is the branch the band belongs to, so it is
// the row that has to carry the caveat. The 10.5px line under the block can only
// hold one sentence: when BOTH the near-trigger and the narrow-band facts are
// true and the combined wording does not fit, it falls back to the near-trigger
// sentence and the band fact is dropped (tonight: triggers 0.73 over and 0.27
// under a 736.27 close, band 736-737 = 1.00 wide against a typical day of 7.96,
// and only the trigger half printed). Meanwhile the ELSE rule said "quiet drift
// into the 737 pin" in exactly the voice it uses when the band is 8 points wide.
// Caption and sidecar only -- the grader scores a RANGE close against e.chartPin
// and never this string, and the wave, the waypoint and the band edges are
// unchanged. Logged 2026-12-24, shipped on the next night it fired.
const narrowBand = expected > 0 && bandWidth < expected * NARROW_BAND;
const narrowTail = () => (narrowBand
  ? ` that band is ${bandWidth.toFixed(2)} wide against a typical day of ${expected.toFixed(2)}, so it is the unlikely branch.`
  : '');
// Both conditions can be true at once and only the first was ever printed,
// because this returned on the near-trigger branch before it reached the band
// test. Seen on 2026-10-28, 11-03 and 11-11: on the 11-11 map the up trigger 750
// sat 0.08 over a 749.92 close AND the 745-750 band was 5.00 wide against a
// typical day of 19.99, a quarter of a normal session, and the note said only the
// first. Two true facts, one of them silently dropped. They are now joined.
// The line has exactly one row (H-34, with the footer 18px under it), so a
// combined sentence that will not fit falls back to the near-trigger sentence,
// which is what used to print. The single-condition wordings are unchanged, so
// nothing moves on a night where only one of the two fires.
// RULE (2026-12-30): the near-trigger sentence used to end "so LO-HI is the
// narrow branch", which is a claim about the band's WIDTH that the near-trigger
// test never measures. On the 12-31 map the down trigger sat 0.61 under a 729.61
// close while the band was 729-737, 8.00 wide against a typical day of 6.93:
// 115% of a normal session, called narrow. The near-trigger fact is about
// LIKELIHOOD (that road fires at the bell, so the band is not the default), so
// it now says "the unlikely branch", matching the band note's own wording. Width
// is only asserted on the `narrowBand` branch, which actually measures it.
// Caption only -- no level, waypoint, band edge or grade moves.
const triggerNote = (() => {
  if (!(expected > 0)) return null;
  const near = [];
  if (gapUp != null && gapUp <= expected * NEAR_TRIGGER) near.push(`the up trigger ${upTrigger} is ${gapUp.toFixed(2)} over spot`);
  if (gapDown != null && gapDown <= expected * NEAR_TRIGGER) near.push(`the down trigger ${downTrigger} is ${gapDown.toFixed(2)} under spot`);
  const narrow = narrowBand;
  const nearNote = near.length
    ? `${near.join(' and ')}, against a typical day of ${expected.toFixed(2)}: `
      + `${near.length > 1 ? 'those roads fire' : 'that road fires'} on the open, so holding ${rangeLo}-${rangeHi} is the unlikely branch, not the default.`
    : null;
  const bandNote = narrow
    ? `the quiet range ${rangeLo}-${rangeHi} is ${bandWidth.toFixed(2)} wide against a typical day of `
      + `${expected.toFixed(2)}, so holding it is the unlikely branch tonight.`
    : null;
  if (nearNote && bandNote) {
    const both = `${near.join(' and ')}, and the quiet range ${rangeLo}-${rangeHi} is only `
      + `${bandWidth.toFixed(2)} wide, against a typical day of ${expected.toFixed(2)}: `
      + `${near.length > 1 ? 'those roads fire' : 'that road fires'} on the open and holding that range is the unlikely branch.`;
    return textW(both, 10.5) <= W - PAD_L - PAD_R ? both : nearNote;
  }
  return nearNote || bandNote;
})();

// PLAN LEVELS: only levels within a typical day's reach are named (scored).
// Replay over the 15 live graded sessions (2026-10-29): 17 of 39 named levels
// were never approached, and 5 sessions graded 0 tested. The --band (default
// 1.4% of spot, ~10 points on SPY) draws levels no session visits. A level
// further than REACH x the typical day (`expected`) from spot is still drawn,
// dimmed with the `*` tail mark, but is written to the ledger as null (kept in
// `beyond` for audit) so it is never scored. This changes WHAT IS SCORED: it
// removes levels that could only ever be UNTESTED. Replay at 1.5x kept all 17
// tested levels and dropped 4 of the 17 untested. Never widen it to pad the
// sample; a tested level is never dropped by it because tested levels are by
// construction near price.
const REACH = 1.5;
const inReach = (v) => v != null && Math.abs(v - spot) <= REACH * expected;

// Whether the number the DOWN road quotes is a level the grader will ever check.
// The down trigger falls shelf -> cushion -> put wall, and only the first two are
// claims: a trapdoor and a put wall are short-gamma strikes that SKILL.md is
// explicit are crowds, not floors, so the grader reports them and never scores
// them. The IF row prints them the same way either way, so a reader has been
// reading "IF it goes below 757" as a claim on nights the record cannot test.
// Replay over the ledger (see record.downMarker): of the 20 live sessions whose
// down kind is on record, 15 quoted the unscoreable kind. Reported only --
// grading reads e.shelf / e.cushion directly and is not touched by this.
const downKind = downShown == null ? null
  : downShown === shelfLvl ? (shelfLvl.netGex >= 0 ? 'shelf' : 'trapdoor')
  : downShown === cushion ? 'cushion'
  : downShown === floor ? 'put wall' : null;
const downScored = (downKind === 'shelf' || downKind === 'cushion') && inReach(downTrigger);

// The same question on the UP side, which the 11-12 down-road change left
// unasked. The up trigger falls brake -> ceiling -> accelerant -> flip, and the
// accelerant is the mirror of the put wall: a SHORT-gamma strike that SKILL.md
// is explicit price speeds UP through, so the map draws it and the grader never
// scores it. On a put-heavy book brake and gate are routinely null (see the
// per-side WALL candidate), so the IF row leads with the accelerant and reads
// "IF it goes up through 727" as a claim the record cannot test. Reported only:
// grading reads e.brake / e.gate / e.flip directly and is not touched by this.
const upKind = upShown == null ? (upTrigger != null ? 'flip' : null)
  : upShown === brake ? 'brake'
  : upShown === gate ? 'ceiling'
  : upShown === accel ? 'accelerant' : null;
const upScored = (upKind === 'brake' || upKind === 'ceiling' || upKind === 'flip') && inReach(upTrigger);

// The chart marks a level past REACH by dimming it and tailing it with `*`, and
// the ledger writes it as null under `beyond` so it is never scored. The prose
// did neither: the UP rule quotes the flip whenever the flip is over spot, and
// the flip is not a strike, so it is the one number on the map that routinely
// sits well past a typical day. On 10 of the 56 ledger entries (10-30, 11-02,
// 11-03, 11-05, 11-16 through 11-20, 12-10) the published IF row named an
// up-side flip between 1.5 and 3.1 typical days away in exactly the voice it
// uses for a brake two points overhead. Say how far up it is. Reported only:
// grading reads the ledger's levels and is not touched by this.
const daysAway = (v) => (Math.abs(v - spot) / expected).toFixed(1);
const farFlip = flip > spot && !inReach(flip);
const flipTail = farFlip ? `, ${daysAway(flip)} typical days up` : '';

const sideFilter = (pts_, up) => pts_.filter((w) => w && (up ? w.at > spot : w.at < spot));

const roads = [
  {
    key: 'UP',
    col: C.call,
    // Led by the brake, not the flip. In the first 10 graded sessions the flip
    // held on the close 3 of 6 times, a coin flip; brakes and ceilings held 5/5.
    // The flip is kept as context (which regime dealers are in), not as the
    // trigger a reader acts on.
    // Read off `upLead`, not off brake/gate/accel again: the chain is identical
    // when nothing is demoted, and when something is, the header and the ELSE
    // band edge (both built from upLead) stay the same number. The rule prose
    // below still names the demoted level, the same way the IF row keeps
    // describing the flip on a night the flip does not lead it.
    // `upLead == null` is tested FIRST. Every arm below compares upLead against a
    // level that can itself be null on a put-heavy book, and `null === null` is
    // true, so an empty UP side used to match the brake arm and dereference
    // `brake.strike`. `upKind` and `downKind` already guard this way; this arm
    // did not, and it fired the first night brake, gate AND accel were all null
    // together (2026-12-14 book).
    cond: upShown == null ? (upTrigger != null ? `up through the ${upTrigger} flip` : 'higher')
      : upShown === brake ? `up into ${brake.strike}`
      : upShown === gate ? `up into ${gate.strike}`
      : upShown === accel ? `up through ${accel.strike}`
      : upTrigger != null ? `up through the ${upTrigger} flip`
      : 'higher',
    rule: gate
      ? ((flip > spot ? `under the flip (${flip.toFixed(2)}${flipTail}) dealers chase, so it can get there fast. ` : '') + (brake
          ? (upDemotedLead === brake
              ? `${accel ? `rips through ${accel.strike}, then ` : ''}${brake.strike} is the next level up.${demotedTail('brake')} ceiling ${gate.strike}${demotedTailShort('ceiling')}.`
              : `${accel ? `rips through ${accel.strike}, then ` : ''}stalls at ${brake.strike}${leadRecord('brake')}: it can wick over, it tends to close under. ceiling ${gate.strike}${demotedTailShort('ceiling')}.`)
          : (upDemotedLead === gate
              ? `${accel ? `rips through ${accel.strike}. ` : ''}nothing gives until ${gate.strike}.${demotedTail('ceiling')}`
              : `${accel ? `rips through ${accel.strike}. ` : ''}nothing gives until ${gate.strike}${leadRecord('ceiling')}, and it tends to close under that.`)))
      : `${accel ? `rips through ${accel.strike}. ` : ''}no long-gamma strike above spot, so nothing in the book brakes it${flip > spot ? `; over ${flip.toFixed(2)} dealers stop chasing${flipTail}` : ''}.`,
    side: -1,
    pts: [
      flip > spot ? { at: flip, tag: `${flip.toFixed(2)} FLIP`, note: 'dealers stop chasing, start braking' } : null,
      accel ? { at: accel.strike, tag: `${accel.strike} ACCELERANT`, note: `${oiFmt(accel.callOi)} calls, dealers buy into strength` } : null,
      brake ? { at: brake.strike, tag: `${brake.strike} BRAKE`, note: 'wicks through, closes under' } : null,
      gate ? { at: gate.strike, tag: `${gate.strike} CEILING`, note: 'move dies here' } : null,
    ], up: true,
  },
  {
    key: 'RANGE',
    col: C.pin,
    isElse: true,
    labelBelow: true,
    cond: `between ${rangeLo} and ${rangeHi}`,
    // RULE (2026-12-28): the 12-22 and 12-23 changes put a live record next to the
    // level that leads an IF row and the one that ends it, but the ELSE row was not
    // an IF row and was left out. The pin is the ONLY claim the RANGE road makes --
    // on a RANGE verdict the grader scores the close against `chartPin` and nothing
    // else -- so it was the one road still asserting flat, with `pin` sitting at 4 of
    // 8 tested. That is the same selection effect the 12-23 change was shipped to
    // fix, one row lower. Caption and sidecar only: the grader reads e.chartPin
    // directly and never this string, and the wave, the waypoint and the ELSE band
    // edges are unchanged.
    rule: (negGamma
      ? `chop around the ${pin} pin${leadRecord('pin')}. it knifes both edges.${pinDemotedTail()}`
      : `quiet drift into the ${pin} pin${leadRecord('pin')}.${pinDemotedTail()}`) + narrowTail(),
    side: -1,
    wave: true,
    pts: [{ at: pin, tag: `${pin} PIN`, note: pinNet === null ? 'no listed strike here, regime unknown'
        : pinNet < 0 ? 'short gamma, so it chops hard' : 'long gamma, so it settles' }],
  },
  {
    key: 'DOWN',
    col: C.put,
    cond: `below ${downTrigger}`,
    rule: (() => {
      // The shelf is a real listed strike (it came off the ladder), so the old
      // "missing strike defaults to a SHELF" trap cannot recur here.
      if (shelfLvl) {
        // A demoted shelf is still the first level down, but "leans on" is an
        // assertion its live record does not carry, so the head sentence names
        // the level and quotes the record instead (2026-12-21).
        const head = shelfLvl.netGex < 0 ? `trapdoor at ${shelfLvl.strike}.`
          : downDemotedLead === shelfLvl ? `${shelfLvl.strike} is the next level down.${demotedTail('shelf')}`
          : `leans on ${shelfLvl.strike}${leadRecord('shelf')}.`;
        const lead = shelfLvl.netGex >= 0
          ? `${head} lose it and `
          : `${head} through it, `;
        if (!floor) return `${head} no readable structure below it.`;
        if (cushion) return `${lead}thin air. only real bid is ${cushion.strike}. then ${floor.strike}.`;
        if (pocket) return `${lead}open air. ${pocket.lo} to ${pocket.hi} is empty. next stop ${floor.strike}.`;
        return `${lead}no thin band above ${floor.strike}. grind, not a drop.`;
      }
      // No shelf, so there is nothing to lose between here and the trigger: the
      // trigger IS the first real bid, and the sentence describes what is under it.
      if (cushion) {
        return floor
          ? `that bid is thin${leadRecord('cushion')}, the only dealer buying above ${floor.strike}. under it the ${floor.strike} put wall, which is a crowd, not a floor.`
          : `that bid is thin${leadRecord('cushion')}, and there is no readable structure under it.`;
      }
      if (floor) {
        return pocket
          ? `open air above it: ${pocket.lo} to ${pocket.hi} is empty. the put wall is a crowd, not a floor.`
          : 'the put wall is a crowd, not a floor, and there is nothing readable under it.';
      }
      return 'no readable structure below spot.';
    })(),
    side: 1,
    pts: floor || shelfLvl
      ? [
          shelfLvl
            ? (shelfLvl.netGex >= 0
                ? { at: shelfLvl.strike, tag: `${shelfLvl.strike} LAST SHELF`, note: 'the last thing to lean on' }
                : { at: shelfLvl.strike, tag: `${shelfLvl.strike} TRAPDOOR`, note: `${oiFmt(shelfLvl.putOi)} puts, and dealers sell into it` })
            : null,
          cushion
            ? { at: cushion.strike, tag: `${cushion.strike} THIN CUSHION`, note: 'only dealer buying down here, and it is small', open: true }
            : pocket
              ? { at: (pocket.lo + pocket.hi) / 2, tag: 'EMPTY', note: `${pocket.lo} to ${pocket.hi}, nothing here`, open: true }
              : null,
          floor ? { at: floor.strike, tag: `${floor.strike} PUT WALL`, note: `${oiFmt(floor.putOi)} puts. the fight is here` } : null,
        ].filter(Boolean)
      : [{ at: Math.round(lo), tag: `${Math.round(lo)}`, note: 'no thin band below' }],
    up: false,
  },
];

// ── svg ─────────────────────────────────────────────────────────────────────
let s = '';
const push = (x) => { s += x; };

push(`<rect width="${W}" height="${H}" fill="${C.bg}"/>`);

// header
push(`<text x="${PAD_L}" y="46" font-family="'Share Tech Mono',monospace" font-size="30" fill="${C.text}" letter-spacing="1">TOMORROW'S MAP <tspan fill="${C.green}">${esc(sym)}</tspan></text>`);
push(`<text x="${PAD_L}" y="72" font-family="'JetBrains Mono',monospace" font-size="13" fill="${C.dim}">spot ${spot.toFixed(2)} · flip ${flip.toFixed(2)} · pin ${pin} · net GEX ${fmtM(gex.totalGEX)}${survivors && expiringShare >= 0.005 ? ` · levels exclude the ${(expiringShare * 100).toFixed(0)}% of gamma that does not survive to the next session` : ''}</text>`);
const pillC = negGamma ? C.coral : C.green;
push(`<rect x="${W - PAD_R - 330}" y="26" width="330" height="34" rx="17" fill="${negGamma ? '#1a0e11' : '#0c1a13'}" stroke="${pillC}" stroke-opacity="0.45"/>`);
push(`<text x="${W - PAD_R - 165}" y="48" text-anchor="middle" font-family="'JetBrains Mono',monospace" font-size="14" fill="${pillC}">${negGamma ? 'NEGATIVE GAMMA / moves get amplified' : 'POSITIVE GAMMA / moves get damped'}</text>`);
push(`<text x="${W - PAD_R}" y="76" text-anchor="end" font-family="'JetBrains Mono',monospace" font-size="11" fill="${C.dim}">as of ${new Date().toISOString().slice(0, 16).replace('T', ' ')}Z</text>`);

// plot frame + tomorrow tint
push(`<rect x="${PAD_L}" y="${PAD_T}" width="${PLOT_W}" height="${PLOT_H}" fill="${C.panel}" stroke="${C.line}"/>`);
push(`<rect x="${FWD_X}" y="${PAD_T}" width="${FWD_W}" height="${PLOT_H}" fill="#0c0c14"/>`);

// Which side of the flip you are on is the single most important fact on this
// half of the chart, so it gets colour rather than a line to read.
// The two band captions sit at a fixed offset from the flip, so when a waypoint
// lands on roughly the same price as the flip they print straight through each
// other. That happened on 2026-10-12: flip 774.90 and a 775 LAST SHELF rendered
// one on top of the other and neither was readable. The tint carries the same
// meaning on its own, so the caption yields to the waypoint rather than moving,
// which would put it next to a price that is not the flip.
const flipBandY = Math.max(PAD_T, Math.min(PAD_T + PLOT_H, Y(flip)));
{
  const yf = flipBandY;
  push(`<rect x="${FWD_X}" y="${PAD_T}" width="${FWD_W}" height="${yf - PAD_T}" fill="${C.call}" fill-opacity="0.05"/>`);
  push(`<rect x="${FWD_X}" y="${yf}" width="${FWD_W}" height="${PAD_T + PLOT_H - yf}" fill="${C.put}" fill-opacity="0.055"/>`);
}

// Everything outside a typical day's excursion is a tail. Drawing 772 as far
// from spot as 761 made a 4-point move look as ordinary as a 7-point one.
const emHi = spot + expected, emLo = spot - expected;
let emCaption = null;
{
  const y1 = Math.max(PAD_T, Y(emHi)), y2 = Math.min(PAD_T + PLOT_H, Y(emLo));
  push(`<rect x="${FWD_X}" y="${PAD_T}" width="${FWD_W}" height="${y1 - PAD_T}" fill="${C.bg}" fill-opacity="0.5"/>`);
  push(`<rect x="${FWD_X}" y="${y2}" width="${FWD_W}" height="${PAD_T + PLOT_H - y2}" fill="${C.bg}" fill-opacity="0.5"/>`);
  for (const yy of [y1, y2]) {
    push(`<line x1="${FWD_X}" y1="${yy}" x2="${W - PAD_R}" y2="${yy}" stroke="${C.dim}" stroke-width="0.8" stroke-opacity="0.45" stroke-dasharray="6 6"/>`);
  }
  // Deferred to after the waypoint labels have claimed their rows. On 2026-10-16
  // this caption and the FLIP waypoint's note were written on the same line and
  // the two sentences overlapped into unreadable mush.
  emCaption = { y1, text: `beyond a typical day (+/- ${expected.toFixed(2)})` };
}

// price rail
{
  const step = (yHi - yLo) > 18 ? 5 : 2;
  for (let v = Math.ceil(yLo / step) * step; v <= yHi; v += step) {
    push(`<line x1="${PAD_L}" y1="${Y(v)}" x2="${W - PAD_R}" y2="${Y(v)}" stroke="${C.line}" stroke-opacity="0.7"/>`);
    push(`<text x="${PAD_L - 8}" y="${Y(v) + 4}" text-anchor="end" font-family="'JetBrains Mono',monospace" font-size="10.5" fill="${C.dim}">${v}</text>`);
  }
}

// the drive so far, as candles
const BUCKET = [5, 10, 15, 30, 60].find((m) => PAST_W / (pts.length / m) >= 5) || 60;
const candles = buildCandles(BUCKET);
const cw = Math.max(2, (PAST_W / candles.length) * 0.66);
for (const k of candles) {
  const x = (X(k.i0) + X(k.i1)) / 2;
  const up = k.c >= k.o;
  const col = up ? C.call : C.put;
  push(`<line x1="${x.toFixed(1)}" y1="${Y(k.h).toFixed(1)}" x2="${x.toFixed(1)}" y2="${Y(k.l).toFixed(1)}" stroke="${col}" stroke-width="1" stroke-opacity="0.9"/>`);
  const yTop = Y(Math.max(k.o, k.c)), yBot = Y(Math.min(k.o, k.c));
  push(`<rect x="${(x - cw / 2).toFixed(1)}" y="${yTop.toFixed(1)}" width="${cw.toFixed(1)}" height="${Math.max(1, yBot - yTop).toFixed(1)}" fill="${col}" fill-opacity="${up ? 0.85 : 0.95}"/>`);
}
push(`<text x="${PAD_L + 8}" y="${PAD_T + 36}" font-family="'JetBrains Mono',monospace" font-size="9.5" fill="${C.dim}">${BUCKET}m candles</text>`);
// The graded session's high/low markers are price labels centred on their tick.
// A gap label is pinned at X(i)+5 of the session's first tick, and an opening
// gap is precisely the case where that first tick is also the session extreme,
// so the two print through each other. Collect the marker x's up front so the
// gap label can step clear of them.
const markerXs = [];
if (report) {
  const ri = pts.map((q, i) => (dayKey(q.t) === report.day ? i : -1)).filter((i) => i >= 0);
  if (ri.length) {
    markerXs.push(
      X(ri.reduce((b, i) => (pts[i].px < pts[b].px ? i : b), ri[0])),
      X(ri.reduce((b, i) => (pts[i].px > pts[b].px ? i : b), ri[0])),
    );
  }
}

sessions.forEach((d, k) => {
  const i = pts.findIndex((p) => dayKey(p.t) === d);
  push(`<text x="${X(i) + 5}" y="${PAD_T + PLOT_H - 8}" font-family="'JetBrains Mono',monospace" font-size="10" fill="${C.dim}">${d.slice(5)}</text>`);
  // The overnight gap is the map's biggest single risk and it used to be
  // invisible: just white space between two candles.
  if (k === 0) return;
  const prevPx = pts.filter((q) => dayKey(q.t) === sessions[k - 1]).map((q) => q.px);
  const g = pts[i].px - prevPx[prevPx.length - 1];
  if (Math.abs(g) < 0.4) return;
  const y1 = Y(prevPx[prevPx.length - 1]), y2 = Y(pts[i].px);
  push(`<line x1="${X(i)}" y1="${y1}" x2="${X(i)}" y2="${y2}" stroke="${C.pin}" stroke-width="2" stroke-opacity="0.55"/>`);
  // The label used to be pinned 5px right of its own gap line and stepped to
  // +24 only when a session high/low marker sat near it. Both offsets put it
  // into the NEXT session's candles, which is the one thing behind it that is
  // real price: on 2026-12-08 "gap +0.99" was drawn across two red bodies, and
  // at +5 it reads as sitting on the orange line it annotates (logged 11-27,
  // 11-29, 11-30). The candles are known here, so the label now picks whichever
  // side of the line has less behind it, and takes the background halo the
  // waypoint labels have had since 2026-10-27 for whatever is left.
  const gLab = `gap ${g > 0 ? '+' : ''}${g.toFixed(2)}`;
  const gw = textW(gLab, 9.5);
  const gy = (y1 + y2) / 2 + 3;
  const candleHits = (x0, x1) => candles.filter((k) => {
    const cx = (X(k.i0) + X(k.i1)) / 2;
    if (cx + cw / 2 < x0 || cx - cw / 2 > x1) return false;
    return Y(k.h) <= gy + 4 && Y(k.l) >= gy - 11;
  }).length;
  const markerHits = (x0, x1) => markerXs.filter((mx) => mx + 20 > x0 && mx - 20 < x1).length;
  const placements = [
    { x: X(i) + 5, anchor: 'start', x0: X(i) + 5, x1: X(i) + 5 + gw },
    { x: X(i) - 5, anchor: 'end', x0: X(i) - 5 - gw, x1: X(i) - 5 },
    { x: X(i) + 24, anchor: 'start', x0: X(i) + 24, x1: X(i) + 24 + gw },
  ].filter((o) => o.x0 >= PAD_L + 4 && o.x1 <= FWD_X - 4);
  const gPos = placements
    .map((o, rank) => ({ o, rank, score: candleHits(o.x0, o.x1) + markerHits(o.x0, o.x1) * 3 }))
    .sort((a, b) => a.score - b.score || a.rank - b.rank)[0];
  const gAt = gPos ? gPos.o : { x: X(i) + 5, anchor: 'start' };
  const G_HALO = `stroke="${C.bg}" stroke-width="2.5" stroke-linejoin="round" paint-order="stroke" stroke-opacity="0.9"`;
  push(`<text x="${gAt.x.toFixed(1)}" y="${gy}" text-anchor="${gAt.anchor}" font-family="'JetBrains Mono',monospace" font-size="9.5" fill="${C.pin}" fill-opacity="0.85" ${G_HALO}>${gLab}</text>`);
});
push(`<text x="${PAD_L + 8}" y="${PAD_T + 20}" font-family="'JetBrains Mono',monospace" font-size="11" fill="${C.dim}" letter-spacing="2">THE LAST ${sessions.length} SESSIONS</text>`);
// Last night's call, drawn back over the session it was made for. Green means
// the level did what the map said it would; red means it did not.
if (report) {
  const idxs = pts.map((q, i) => (dayKey(q.t) === report.day ? i : -1)).filter((i) => i >= 0);
  const x0 = X(idxs[0]), x1 = X(idxs[idxs.length - 1]);
  push(`<rect x="${x0}" y="${PAD_T}" width="${x1 - x0}" height="${PLOT_H}" fill="${C.text}" fill-opacity="0.025"/>`);
  push(`<text x="${x0 + 3}" y="${PAD_T + 38}" font-family="'JetBrains Mono',monospace" font-size="10" fill="${C.dim}" letter-spacing="1">${report.partial ? 'TODAY SO FAR' : 'LAST CALL'}</text>`);
  const byLvl = Object.fromEntries(report.checks.map((c) => [c.lvl, c]));
  for (const lvl of report.levels) {
    const y = Y(lvl);
    if (y < PAD_T || y > PAD_T + PLOT_H) continue;
    const c = byLvl[lvl];
    // untested levels are drawn grey: price never went near them, so they were
    // neither right nor wrong and must not read as a green tick.
    const col = !c || !c.tested ? C.dim : c.ok ? C.call : C.put;
    push(`<line x1="${x0}" y1="${y}" x2="${x1}" y2="${y}" stroke="${col}" stroke-width="1.2" stroke-opacity="${c && c.tested ? 0.75 : 0.28}" stroke-dasharray="3 3"/>`);
  }
  // where it actually turned
  const loI = idxs.reduce((b, i) => (pts[i].px < pts[b].px ? i : b), idxs[0]);
  const hiI = idxs.reduce((b, i) => (pts[i].px > pts[b].px ? i : b), idxs[0]);
  // The turn markers are centred under their dot, and the session's high or low
  // very often prints in the last hour, which puts the dot against FWD_X and the
  // centred label halfway into the forward panel. The spot label "752.15 now"
  // starts at FWD_X + 10 and sits within a few pixels of the same row whenever
  // the close is near the extreme, so the two numbers get written through each
  // other: on 2026-11-02 the low was 751.77 and the close 752.15, and the chart
  // read "751.752.15 now". The marker belongs to the history panel, so it is
  // right-aligned to stop short of the divider rather than crossing it.
  for (const [i, px] of [[loI, report.low], [hiI, report.high]]) {
    const txt = px.toFixed(2);
    const cx = X(i);
    const half = textW(txt, 10) / 2;
    const anchor = cx + half > FWD_X - 6 ? 'end' : 'middle';
    const tx = anchor === 'end' ? FWD_X - 6 : cx;
    push(`<circle cx="${cx}" cy="${Y(px)}" r="4" fill="${C.bg}" stroke="${C.text}" stroke-width="1.6"/>`);
    push(`<text x="${tx}" y="${Y(px) + (px === report.low ? 16 : -8)}" text-anchor="${anchor}" font-family="'JetBrains Mono',monospace" font-size="10" fill="${C.text}">${txt}</text>`);
  }
}

push(`<line x1="${FWD_X}" y1="${PAD_T}" x2="${FWD_X}" y2="${PAD_T + PLOT_H}" stroke="${C.dim}" stroke-opacity="0.45" stroke-dasharray="3 4"/>`);
// "TOMORROW" is only true when the next session is the next calendar day. On a
// holiday eve it is not, and the panel used to claim a session that is closed.
const fwdLabel = nextSessionIsTomorrow
  ? (nextSessionShort ? `TOMORROW · ${nextSession.slice(5)} HALF DAY` : 'TOMORROW')
  : `NEXT SESSION · ${nextSession ? nextSession.slice(5) : '?'}${nextSessionShort ? ' HALF DAY' : ''}`;
push(`<text x="${FWD_X + 12}" y="${PAD_T + 20}" font-family="'JetBrains Mono',monospace" font-size="11" fill="${C.dim}" letter-spacing="2">${esc(fwdLabel)}</text>`);
if (thinBook) {
  push(`<rect x="${FWD_X + 12}" y="${PAD_T + 56}" width="440" height="24" rx="5" fill="${C.coral}" fill-opacity="0.12" stroke="${C.coral}" stroke-opacity="0.4"/>`);
  push(`<text x="${FWD_X + 22}" y="${PAD_T + 73}" font-family="'JetBrains Mono',monospace" font-size="11.5" fill="${C.coral}">THIN BOOK. these levels carry little size, read them lightly.</text>`);
}
if (flipOnPrice) {
  push(`<rect x="${FWD_X + 12}" y="${PAD_T + 28}" width="430" height="24" rx="5" fill="${C.pin}" fill-opacity="0.12" stroke="${C.pin}" stroke-opacity="0.4"/>`);
  push(`<text x="${FWD_X + 22}" y="${PAD_T + 45}" font-family="'JetBrains Mono',monospace" font-size="11.5" fill="${C.pin}">THE FLIP IS SITTING ON PRICE. it has no information today.</text>`);
}

// spot marker: where every road starts
const ys = Y(spot);
push(`<circle cx="${FWD_X}" cy="${ys}" r="5" fill="${C.text}"/>`);
push(`<text x="${FWD_X + 10}" y="${ys + 22}" font-family="'JetBrains Mono',monospace" font-size="12" fill="${C.text}">${spot.toFixed(2)} now</text>`);

// smooth a run of points into a path
function smooth(pp) {
  if (pp.length < 2) return '';
  let d = `M ${pp[0][0].toFixed(1)},${pp[0][1].toFixed(1)}`;
  for (let i = 1; i < pp.length - 1; i++) {
    const mx = (pp[i][0] + pp[i + 1][0]) / 2, my = (pp[i][1] + pp[i + 1][1]) / 2;
    d += ` Q ${pp[i][0].toFixed(1)},${pp[i][1].toFixed(1)} ${mx.toFixed(1)},${my.toFixed(1)}`;
  }
  const l = pp[pp.length - 1];
  d += ` L ${l[0].toFixed(1)},${l[1].toFixed(1)}`;
  return d;
}

const labels = [];
// The RANGE road's name is the one piece of right-gutter text that is not a
// waypoint label, so the caption passes below could not see it. Its row is
// recorded here for them to test against.
let waveNameRow = null;
let waveName = null;
const ROAD_X0 = FWD_X + 14;
// The gutter on the right holds the last waypoint's label on each road: the road
// name plus its note. It used to be a flat 210px, and the note is a sentence, so
// a long one ran off the edge of the image: on 2026-10-16 the UP road read
// "31k calls, dealers buy into stre" with the rest of the word outside the
// canvas. 36 characters of 11px mono is ~245px, so the gutter is now measured
// from the text that is actually going to be drawn in it, capped so the roads
// cannot be squeezed to nothing on a night with very wordy notes.
for (const r of roads) if (r.up !== undefined) r.pts = sideFilter(r.pts, r.up);

// A road's waypoints are listed in narrative order (flip, accelerant, brake,
// ceiling) but drawn at evenly spaced x positions, so the line visits them in
// that order whatever their prices are. Whenever the flip sits above the other
// up-side levels the UP road therefore climbed to the flip and came back DOWN to
// its endpoint, and because smooth() overshoots a turn the curve left the top of
// the plot entirely: on 2026-11-25 the 733.94 flip dot was drawn above the panel
// and the green line exited the canvas on its way to a 727 endpoint. A road that
// goes up and then down is also a whipsaw by construction, which is not what
// either IF row claims. The waypoints are a path now, sorted away from spot, so
// the UP road only ever rises and the DOWN road only ever falls. The far end
// carries the road name (see the label loop), so it is the outermost level the
// road names rather than whichever one happened to be listed last.
for (const r of roads) {
  if (r.up === undefined || r.pts.length < 2) continue;
  r.pts.sort((a, b) => (r.up ? a.at - b.at : b.at - a.at));
}

// The RANGE pin and the first level on a directional road keep landing on the
// same strike (763 on 2026-10-18, 765 on 10-19, 765 again on 10-26), and the two
// labels then stack into a four-line block over one price. They are one level, so
// they get one label: the pin is folded into the directional waypoint's tag and
// note, and the wave keeps only its RANGE name at the right edge. Done here, not
// in the label pass, so the right-hand gutter is still measured from the text
// that actually gets drawn.
{
  const wave = roads.find((r) => r.wave);
  const pinPt = wave && wave.pts[0];
  if (pinPt) {
    for (const r of roads) {
      if (r.wave || !r.pts.length) continue;
      const twin = r.pts.find((w) => !w.open && w.at === pinPt.at);
      if (!twin) continue;
      twin.tag = `${twin.tag} \u00b7 PIN`;
      twin.note = `${twin.note} \u00b7 ${pinPt.note}`;
      wave.pts = [];
      break;
    }
  }
}

const gutterNeed = Math.max(0, ...roads.map((r) => {
  if (r.wave) return textW(r.key, 15);
  if (!r.pts.length) return 0;
  const w = r.pts[r.pts.length - 1];
  return GUT_PAD + Math.max(textW(`${r.key} \u00b7 ${w.tag} *`, 13), textW(w.note, 11));
}));
const ROAD_W = FWD_W - Math.min(Math.max(210, Math.ceil(gutterNeed) + 30), Math.round(FWD_W * 0.46));

for (const r of roads) {
  if (r.up !== undefined) r.pts = sideFilter(r.pts, r.up);
  if (!r.pts.length && !r.wave) continue;
  // waypoint x positions march evenly out along the road
  const n = r.pts.length;
  const xs = r.wave
    ? r.pts.map(() => ROAD_X0 + ROAD_W * 0.3)
    : r.pts.map((_, i) => ROAD_X0 + ROAD_W * ((i + 1) / n));

  let path;
  if (r.wave) {
    // the range road oscillates instead of going anywhere
    const wp = [[FWD_X, ys]];
    const cycles = 3.5, steps = 48;
    // The wave is centred on the pin, which is rarely centred in the band. It must
    // also stay inside its own box: on 2026-10-14 the band ran 775-780 with the pin
    // at 779 and the "quiet drift" road swung a full typical day and poked through
    // the ceiling it was supposed to be held under. That used to be done by capping
    // the amplitude at the pin's distance to the nearer edge, which collapsed to
    // zero whenever the pin WAS an edge: on 2026-10-28 and again on 2026-11-02 the
    // pin sat exactly on the band's low edge and "it chops hard" was drawn as a dead
    // straight line. The swing height is fixed now and the CENTRE is clamped into
    // the band instead, so the wave always oscillates and still never leaves the
    // box. The clamp is always possible because the swing is half the band's height.
    const halfBand = (rangeHi - rangeLo) / 2;
    const amp = halfBand * 0.5;
    const waveMid = Math.min(Math.max(pin, rangeLo + amp), rangeHi - amp);
    for (let i = 1; i <= steps; i++) {
      const f = i / steps;
      const px = waveMid + Math.sin(f * Math.PI * 2 * cycles) * amp;
      wp.push([ROAD_X0 + ROAD_W * f, Y(px)]);
    }
    path = smooth(wp);
    // the box it chops inside
    push(`<rect x="${FWD_X}" y="${Y(rangeHi)}" width="${ROAD_X0 + ROAD_W - FWD_X}" height="${Y(rangeLo) - Y(rangeHi)}" fill="${r.col}" fill-opacity="0.035" stroke="${r.col}" stroke-opacity="0.22" stroke-dasharray="4 5"/>`);
  } else {
    path = smooth([[FWD_X, ys], ...r.pts.map((w, i) => [xs[i], Y(w.at)])]);
  }
  push(`<path d="${path}" fill="none" stroke="${r.col}" stroke-width="${r.wave ? 2 : 2.6}" stroke-opacity="${r.wave ? 0.6 : 0.9}" stroke-linecap="round"/>`);

  // waypoints
  r.pts.forEach((w, i) => {
    const x = xs[i], y = Y(w.at);
    if (w.open) {
      // an air pocket is drawn as a gap in the road, not a stop on it
      push(`<circle cx="${x}" cy="${y}" r="4" fill="none" stroke="${r.col}" stroke-width="1.6" stroke-dasharray="2 2"/>`);
    } else {
      const reach = inReach(w.at);
      push(`<circle cx="${x}" cy="${y}" r="5.5" fill="${C.bg}" stroke="${r.col}" stroke-width="2.4" stroke-opacity="${reach ? 1 : 0.4}"/>`);
    }
    // The road arrives from the lower/upper left and leaves to the right, so the
    // only reliably empty quadrant is back over the shoulder. Last stop is the
    // exception: nothing follows it, so its label can sit out front.
    const last = i === n - 1;
    const tx = last ? x + 12 : x - 12;
    // Only the last waypoint's note runs toward the canvas edge, which is the
    // one that gets cut off. The others are end-anchored and run back LEFT from
    // their dot, and nothing stopped them at the forward/history divider: on
    // 2026-11-19 the merged "66k puts, and dealers sell into it . short gamma, so
    // it chops hard" note was drawn clean across it and ended under the 727.50
    // turn label, on top of real candles. The halo excuses a note crossing a
    // road; it does not excuse one crossing the price panel, because what is
    // behind it there is the chart's own history. Those notes are now wrapped to
    // the room between the dot and the divider, and get a third line, because
    // that column is roughly a third the width the gutter gives the last stop.
    const availW = last ? (W - PAD_R - GUT_PAD) - tx : Math.max(80, tx - (FWD_X + 6));
    labels.push({
      x, y, tx,
      anchor: last ? 'start' : 'end',
      ty: y + (r.labelBelow ? 30 : r.side < 0 ? -28 : 24),
      tag: last && !r.wave ? `${r.key} · ${w.tag}` : w.tag, note: w.note, col: r.col,
      noteLines: wrapNote(w.note, 11, availW, last ? 2 : 3),
      faint: !inReach(w.at),
    });
  });

  // Road name: folded into the final waypoint's tag for the directional roads
  // (see the label loop), drawn on its own only for the wave, which has no
  // waypoint at the far end to carry it.
  if (r.wave) waveName = { x: ROAD_X0 + ROAD_W + 12, y: Y(pin) + 4, col: r.col, key: r.key };
}

// Waypoint labels are placed last, as one pass, so labels from different roads
// cannot land on top of each other. When a label has to move off its dot, a
// leader line keeps the two connected.
labels.sort((a, b) => a.ty - b.ty);
const LBL_H = 34;
// extra rows a wrapped note adds below the tag
const extraH = (L) => 14 * (L.noteLines.length - 1);
let prevL = null;
for (const L of labels) {
  if (prevL && L.ty - prevL.ty < LBL_H + extraH(prevL)) L.ty = prevL.ty + LBL_H + extraH(prevL);
  // -40 leaves room for the note line that hangs 15px below the tag, plus a row
  // for each line a wrapped note added under it
  L.ty = Math.min(Math.max(L.ty, PAD_T + 16), PAD_T + PLOT_H - 40 - extraH(L));
  prevL = L;
}
for (const L of labels) {
  if (Math.abs(L.ty - (L.y + 24)) > 26 || Math.abs(L.ty - L.y) > 40) {
    push(`<line x1="${L.x}" y1="${L.y}" x2="${L.tx}" y2="${(L.ty - 4).toFixed(1)}" stroke="${L.col}" stroke-width="0.8" stroke-opacity="0.35"/>`);
  }
  const op = L.faint ? 0.42 : 1;
  // Labels are de-conflicted against each other but never against the roads, and
  // the roads are curves: smooth() overshoots between waypoints, so a road sits
  // above a dot it arrives at from below -- the same quadrant the label goes in.
  // On 2026-10-27 the UP line was drawn straight through "wicks through, closes
  // under . long gamma, so it settles". Moving the label does not fix this in
  // general (it just trades one neighbour for another in a crowded panel), so the
  // text is cut out of whatever runs behind it instead: a background-coloured
  // outline painted under the glyphs. paint-order keeps the stroke behind the
  // fill, so the letters themselves are untouched and on empty background the
  // halo is invisible.
  const HALO = `stroke="${C.bg}" stroke-width="3" stroke-linejoin="round" paint-order="stroke" stroke-opacity="0.92"`;
  push(`<text x="${L.tx}" y="${L.ty.toFixed(1)}" text-anchor="${L.anchor}" font-family="'JetBrains Mono',monospace" font-size="13" fill="${L.col}" fill-opacity="${op}" font-weight="700" ${HALO}>${esc(L.tag)}${L.faint ? ' *' : ''}</text>`);
  L.noteLines.forEach((ln, li) => {
    push(`<text x="${L.tx}" y="${(L.ty + 15 + li * 14).toFixed(1)}" text-anchor="${L.anchor}" font-family="'JetBrains Mono',monospace" font-size="11" fill="${C.dim}" fill-opacity="${op}" ${HALO}>${esc(ln)}</text>`);
  });
}

// The RANGE road's name, now that the labels have claimed their rows. It used to
// be drawn during road construction, so it could not see them: it sits at the
// pin, and since 2026-10-26 the pin is folded into a directional waypoint's
// label, which puts that label at the same price by construction. One line of
// note cleared it; a wrapped note's second line does not, and on 2026-11-03 "it
// chops hard" was painted straight through "RANGE". The name keeps its row when
// it is free and steps to the nearest clear one when it is not, so it is never
// dropped: it is the only thing naming the quiet road.
if (waveName) {
  const clash = (ny) => labels.some((L) =>
    ny + 4 > L.ty - 11 && ny - 12 < L.ty + 19 + 14 * (L.noteLines.length - 1));
  const ny = [0, 18, -18, 36, -36, 54].map((d) => waveName.y + d).find((c) => !clash(c)) ?? waveName.y;
  waveNameRow = [ny - 12, ny + 4];
  push(`<text x="${waveName.x}" y="${ny}" font-family="'Share Tech Mono',monospace" font-size="15" fill="${waveName.col}" letter-spacing="1">${waveName.key}</text>`);
}

// The flip band captions, now that the waypoint labels have claimed their rows.
// A placed label occupies roughly ty-11 (tag cap height) to ty+19 (bottom of the
// note line that hangs 15px under it); a caption occupies yt-9 to yt+2. Drop the
// caption on any overlap. Both are right-hand text in the forward panel, so the
// vertical test alone is enough and erring toward dropping one is harmless.
// The RANGE road's name is right-gutter text too, and it was not in this test:
// on 2026-10-28 the pin (772) and the flip (771.65) were a third of a point
// apart, so "RANGE" was painted straight through "ABOVE THE FLIP / dealers
// brake" and both words were unreadable. The road name wins -- it is the only
// thing naming that road, while what the flip does is already in the header and
// the IF rows.
const rowTaken = (yt) =>
  labels.some((L) => yt + 2 > L.ty - 11 && yt - 9 < L.ty + 19 + 14 * (L.noteLines.length - 1)) ||
  (waveNameRow != null && yt + 2 > waveNameRow[0] && yt - 9 < waveNameRow[1]);
for (const [yt, col, txt] of [
  [flipBandY - 10, C.call, 'ABOVE THE FLIP / dealers brake'],
  [flipBandY + 20, C.put, 'BELOW THE FLIP / dealers chase'],
]) {
  if (rowTaken(yt)) continue;
  push(`<text x="${W - PAD_R - 10}" y="${yt}" text-anchor="end" font-family="'JetBrains Mono',monospace" font-size="10.5" fill="${col}" fill-opacity="0.75">${txt}</text>`);
}

// Same overlap test for the typical-day band caption. It gets a second row to try
// (just under the dashed line) before it is dropped, because it is the only thing
// on the chart that says how far a normal day travels.
// The forward panel's own "TOMORROW" header sits at PAD_T + 20 and is drawn at
// the same x as this caption. When the typical-day band clamps to the top of the
// plot, the caption's fallback row lands straight through that header, which is
// what 2026-10-19 rendered. Reserve the header row and give the caption a third
// row underneath it.
if (emCaption) {
  const HDR = [PAD_T + 9, PAD_T + 24];
  const taken = (yt) => rowTaken(yt) || (yt + 2 > HDR[0] && yt - 9 < HDR[1]);
  const yt = [emCaption.y1 - 8, emCaption.y1 + 14, emCaption.y1 + 34].find((c) => c > PAD_T + 10 && !taken(c));
  if (yt != null) {
    push(`<text x="${FWD_X + 10}" y="${yt}" font-family="'JetBrains Mono',monospace" font-size="10" fill="${C.dim}">${esc(emCaption.text)}</text>`);
  }
}

// ── how the last one went ───────────────────────────────────────────────────
let SCORE_H = 0;
if (report) {
  const y = PAD_T + PLOT_H + 34;
  SCORE_H = 46;
  const allHit = report.hits === report.total;
  const col = report.partial ? C.cyan : allHit ? C.call : report.hits >= report.total / 2 ? C.pin : C.put;
  push(`<rect x="${PAD_L}" y="${y - 20}" width="${PLOT_W}" height="34" rx="6" fill="${col}" fill-opacity="0.07" stroke="${col}" stroke-opacity="0.25"/>`);
  push(`<text x="${PAD_L + 16}" y="${y + 3}" font-family="'JetBrains Mono',monospace" font-size="13" fill="${col}" font-weight="700">${report.partial ? 'IN FLIGHT' : 'LAST CALL'}</text>`);
  const lcStr = report.partial ? `${report.day.slice(5)} still open` : `${report.hits}/${report.total} tested on ${report.day.slice(5)}`;
  push(`<text x="${PAD_L + 130}" y="${y + 3}" font-family="'JetBrains Mono',monospace" font-size="13" fill="${C.text}">${lcStr}</text>`);
  // Same fixed-column trap as the IF rows: a two-digit score ("12/16 tested on
  // 10-23") already reaches the old 290 summary column.
  const sumX = PAD_L + Math.max(290, 130 + textW(lcStr, 13) + 18);
  // The summary grows with the number of levels checked (one clause each, plus
  // the branch and the untested count) and had no right-edge guard, the same
  // defect the road notes had before 2026-11-03. 2026-11-05 was the first to
  // overflow: every named level missed on a -4.4% day, which is the longest
  // summary the grader has ever written (163 chars against the 148 this row
  // has room for), and the chart printed "... · 1 level" with "untested" past
  // the edge of the canvas. Shrink to fit first, because every clause is a
  // graded level and dropping one hides a result; only once the type is as
  // small as it can still be read at do whole clauses go, never mid-word.
  const sumRoom = PAD_L + PLOT_W - 12 - sumX;
  let sumStr = report.summary, sumPx = 13;
  while (sumPx > 10.5 && textW(sumStr, sumPx) > sumRoom) sumPx -= 0.5;
  if (textW(sumStr, sumPx) > sumRoom) {
    const parts = sumStr.split(' · ');
    while (parts.length > 1 && textW(`${parts.join(' · ')} …`, sumPx) > sumRoom) parts.pop();
    sumStr = `${parts.join(' · ')} …`;
  }
  push(`<text x="${sumX}" y="${y + 3}" font-family="'JetBrains Mono',monospace" font-size="${sumPx}" fill="${C.dim}">${esc(sumStr)}</text>`);
}

// ── the if / else ───────────────────────────────────────────────────────────
const IF_T = PAD_T + PLOT_H + 40 + SCORE_H;
// UP and DOWN are the two IFs; the range case is what is left over.
const ifRows = [...roads.filter((r) => !r.isElse), ...roads.filter((r) => r.isElse)];
ifRows.forEach((r, i) => {
  const y = IF_T + i * 42;
  const kw = r.isElse ? 'ELSE' : 'IF';
  push(`<rect x="${PAD_L}" y="${y - 20}" width="${PLOT_W}" height="34" rx="6" fill="${r.col}" fill-opacity="0.06"/>`);
  push(`<text x="${PAD_L + 16}" y="${y + 3}" font-family="'JetBrains Mono',monospace" font-size="13" fill="${r.col}" font-weight="700">${kw}</text>`);
  const condStr = kw === 'ELSE' ? `it holds ${r.cond}` : `it goes ${r.cond}`;
  push(`<text x="${PAD_L + 74}" y="${y + 3}" font-family="'JetBrains Mono',monospace" font-size="13" fill="${C.text}">${esc(condStr)}</text>`);
  // The rule used to start at a fixed column, so a long condition ran straight
  // through it. On 2026-10-26 "it goes up through the 773.87 flip" overdrew the
  // "no" in "no long-gamma strike above spot", which reverses the sentence.
  const ruleX = PAD_L + Math.max(330, 74 + textW(condStr, 13) + 18);
  // The rule string has no width guard, and the records added to it since
  // 2026-12-21 only make it longer: the 12-23 DOWN row ran to 1015px of the
  // 1150px it had. A rule is a claim, so unlike the LAST CALL summary it is
  // never clipped and no clause is ever dropped; it shrinks until it fits.
  const ruleRoom = PAD_L + PLOT_W - 16 - ruleX;
  let rulePx = 13;
  while (rulePx > 10.5 && textW(r.rule, rulePx) > ruleRoom) rulePx -= 0.5;
  push(`<text x="${ruleX}" y="${y + 3}" font-family="'JetBrains Mono',monospace" font-size="${rulePx}" fill="${C.dim}">${esc(r.rule)}</text>`);
});

// Sits between the IF/ELSE block (last row's box bottom is IF_T + rows*42 - 48)
// and the footer at H-16, so it has its own row and cannot collide with either.
if (triggerNote) {
  push(`<text x="${PAD_L}" y="${H - 34}" font-family="'JetBrains Mono',monospace" font-size="10.5" fill="${C.pin}" fill-opacity="0.85">${esc(triggerNote)}</text>`);
}

push(`<text x="${PAD_L}" y="${H - 16}" font-family="'JetBrains Mono',monospace" font-size="10.5" fill="${C.dim}">Levels are net gamma exposure by strike. Where dealers are long gamma they brake, where they are short they chase, where there is nothing price travels. Not advice.</text>`);

const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${W}" height="${H}" viewBox="0 0 ${W} ${H}">${s}</svg>`;

// ── render ──────────────────────────────────────────────────────────────────
mkdirSync(OUT, { recursive: true });
// Name the file after the session it maps, not after the clock. At 21:00 ET the
// UTC date is already tomorrow, which made these agree by accident most nights
// and disagree on every holiday eve.
const stamp = (sessionClosed && nextSession) ? nextSession : new Date().toISOString().slice(0, 10);
const png = join(OUT, `${sym.toLowerCase()}_tomorrow_${stamp}.png`);
const html = `<!doctype html><meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;700&family=Share+Tech+Mono&display=swap" rel="stylesheet">
<style>html,body{margin:0;background:${C.bg}}</style>${svg}`;
writeFileSync(join(OUT, `${sym.toLowerCase()}_tomorrow_${stamp}.html`), html);

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 2 });
await page.setContent(html, { waitUntil: 'networkidle' });
await page.waitForTimeout(600);
await page.screenshot({ path: png });
await browser.close();

// Write this map down so the next run can grade it.
const entry = {
  madeAfter: sessions[sessions.length - 1],
  asOf: new Date().toISOString(),
  // `pin` was always the API's maxGammaStrike (787 on 10/06 with spot 779), not
  // the pin the chart draws, so the RANGE road could never be graded. Kept for
  // continuity; chartPin is the one the map actually claims.
  // Plan levels only (see REACH): anything beyond 1.5 typical days is null here
  // and listed under `beyond`, so it is drawn but never scored.
  spot, flip: inReach(flip) ? flip : null, pin: magnet, chartPin: pin, expected,
  // Both yardsticks, the way `flips` records the flip four ways: `expected` is
  // the one this entry was built and will be graded with.
  expectedSources,
  accel: accel ? accel.strike : null,
  brake: brake && inReach(brake.strike) ? brake.strike : null,
  gate: gate && inReach(gate.strike) ? gate.strike : null,
  shelf: shelfLvl && inReach(shelfLvl.strike) ? shelfLvl.strike : null,
  // Which of the two things that slot is tonight. The grader scores a shelf as
  // a floor and only reports a trapdoor; without this it could not tell them
  // apart and scored neither.
  shelfKind: shelfLvl && inReach(shelfLvl.strike) ? (shelfLvl.netGex >= 0 ? 'shelf' : 'trapdoor') : null,
  cushion: cushion && inReach(cushion.strike) ? cushion.strike : null,
  wall: floor ? floor.strike : null,
  beyond: Object.fromEntries(Object.entries({
    flip, brake: brake?.strike, gate: gate?.strike, shelf: shelfLvl?.strike, cushion: cushion?.strike,
  }).filter(([, v]) => v != null && !inReach(v))),
  // The flip three ways (see cumulativeFlip), so the TradingView/TDPro gap and the
  // 0DTE effect are measured. Diagnostic only: the grader reads `flip` above.
  flips: { api: flip, survivors: flipSurvivors, fullBook: flipFullBook, tv: flipTV, proxy: flipProxy },
  // The whole book's net gamma, stored so the blank-session selection question can
  // be answered off the ledger later instead of by remembering what the book looked
  // like. Diagnostic: nothing on the map or in the grade reads it.
  netGEX: gex.totalGEX,
  // The surviving strike ladder the levels were read off, in $M, keyed by strike.
  // WALL is set off `maxAbs` over the WHOLE band, so on a put-heavy book one large
  // put raises the bar the call side has to clear and the map names nothing above
  // spot. Testing a per-side threshold needs the past books, and the ledger only
  // ever stored the levels, not the ladder they came from -- so that replay was
  // blocked. Stored from 2026-11-18 forward. Diagnostic: nothing on the map, in
  // the caption or in the grade reads it.
  ladder: Object.fromEntries(ladder.map((s) => [s.strike, +(s.netGex / 1e6).toFixed(2)])),
};
if (ledgerBroken) {
  console.log('not writing the ledger: it is unreadable and overwriting it would lose the history');
} else if (sessionClosed || ledgerDirty) {
  const kept = ledger.filter((e) => e.madeAfter !== entry.madeAfter);
  if (kept.length) writeFileSync(`${LEDGER}.bak`, JSON.stringify(ledger, null, 2) + '\n');
  if (sessionClosed) kept.push(entry);
  kept.sort((a, b) => a.madeAfter.localeCompare(b.madeAfter));
  mkdirSync(dirname(LEDGER), { recursive: true });
  writeFileSync(LEDGER, JSON.stringify(kept.slice(-120), null, 2) + '\n');
} else {
  console.log('session still open: not writing to the ledger, and the score below is provisional');
}

// The public session-by-session table the note links to. Rebuilt from the ledger
// every run so it can never drift from the published record.
if (sym === 'SPY' && !ledgerBroken) {
  const P = record.paired;
  const frac = (h, t) => (t ? `${h}/${t}` : '<span class="dim">none</span>');
  const label = (r) => r.better === 'map' ? 'Map' : r.better === 'round' ? '$5' : r.better === 'tie' ? 'Tie' : '<span class="dim">n/a</span>';
  const note = (r) => r.mapBlank ? `Map blank: ${r.mapBlank}` : '';
  const trs = [...P.rows].reverse().map((r) => `<tr class="${r.better || 'blank'}"><td>${r.day}</td><td>${frac(r.mapHits, r.mapTotal)}</td><td>${frac(r.roundHits, r.roundTotal)}</td><td>${label(r)}</td><td class="road">${r.branch}</td><td class="note">${note(r)}</td></tr>`).join('\n');
  const stat = (v, k) => `<div class="stat"><b>${v}</b><span>${k}</span></div>`;
  const page = `<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>SPY Tomorrow's Map: the record by session</title>
<meta name="description" content="Every graded session of the SPY Tomorrow's Map next to plain $5 round numbers, scored by the same rule.">
<style>
:root{color-scheme:dark}*{box-sizing:border-box}body{margin:0;background:#0b0d12;color:#d8dce6;font:16px/1.55 system-ui,-apple-system,Segoe UI,sans-serif}
main{max-width:860px;margin:0 auto;padding:32px 16px 56px}h1{font-size:26px;line-height:1.25;margin:0 0 6px;color:#f4f6fb}p{margin:12px 0}.sub,.dim{color:#8791a5}
.stats{display:grid;grid-template-columns:repeat(auto-fit,minmax(130px,1fr));gap:10px;margin:22px 0}.stat{background:#141823;border:1px solid #232938;border-radius:8px;padding:12px}.stat b{display:block;font-size:24px;color:#f0c566}.stat span{font-size:13px;color:#8791a5}
.wrap{overflow-x:auto}table{width:100%;border-collapse:collapse;font-variant-numeric:tabular-nums;font-size:15px}th,td{padding:8px 10px;text-align:left;border-bottom:1px solid #1e2431;white-space:nowrap}th{color:#8791a5;font-weight:600;font-size:13px}
tr.map td:nth-child(4){color:#5fd38d;font-weight:600}tr.round td:nth-child(4){color:#f0876a;font-weight:600}tr.blank{background:#10131b}.road,.note{color:#8791a5;font-size:13px}
h2{font-size:17px;margin:30px 0 6px;color:#f4f6fb}footer{margin-top:30px;font-size:13px;color:#8791a5}
</style></head><body><main>
<h1>SPY Tomorrow's Map: the record by session</h1>
<p class="sub">Graded through ${P.rows.length ? P.rows[P.rows.length - 1].day : 'n/a'}, on the close. Live since the grading rules were fixed on ${RECORD_RESTART}. Rebuilt nightly from the ledger.</p>
<div class="stats">${stat(`${record.hits}/${record.total}`, 'map levels on the right side')}${stat(`${record.nullHits}/${record.nullTotal}`, '$5 round numbers, same rule')}${stat(P.both, 'sessions both sides scored')}${stat(P.mapBetter, 'map did better')}${stat(P.roundBetter, '$5 did better')}${stat(P.tied, 'tied')}</div>
<p>Levels on the same day share one market move, so the fair comparison is by session. Only the ${P.mapBetter + P.roundBetter} sessions where the two differ say anything about which is better${P.inNoise ? ', and that is too few to call an edge' : ''}.</p>
<div class="wrap"><table><thead><tr><th>Session</th><th>Map</th><th>$5</th><th>Better</th><th>Road</th><th></th></tr></thead><tbody>
${trs}
</tbody></table></div>
<h2>How to read it</h2>
<p>A fraction is levels that closed on the right side, out of levels price actually reached. The $5 column scores the same number of plain round numbers on each side of spot, by the same rule. Better compares the two hit rates for that session.</p>
<p>${record.blank} sessions scored nothing for the map. On ${record.blankOutOfReach} it named levels price never reached. On ${record.blankNothing} every level it named was a kind it reports but does not score, such as a put wall. The round numbers still scored on ${P.roundOnly} of those ${record.blank}. The overall rate cannot see these sessions, which is why they stay in the table.</p>
<p>By road, the blank sessions split ${Object.entries(record.blankByBranch).map(([k, v]) => `${v} of ${record.sessionsByBranch[k] ?? '?'} ${k}`).join(', ') || 'n/a'}. Each fraction is that road's blank sessions out of every session that walked it. If one road blanks far more often than the others, the rate is an average over the days that did not go that way rather than over every day it ran.</p>
<footer>Where dealers are long gamma they brake, where they are short they chase. Not advice.</footer>
</main></body></html>
`;
  const pageDir = join(ROOT, 'docs/gamma-record');
  mkdirSync(pageDir, { recursive: true });
  writeFileSync(join(pageDir, 'index.html'), page);
}

console.log(`record so far: ${record.sessions} session(s) graded${record.publishable ? '' : ` -- not publishable until ${MIN_GRADED}`}`
  + (record.blank ? ` | ${record.blank} scored nothing (rate covers ${record.sessions - record.blank})` : '')
  + (record.blank ? ` | blanks by road ${Object.entries(record.blankByBranch).map(([k, v]) => `${k} ${v}`).join(', ')}` : ''));
if (report) console.log(`${report.partial ? 'in flight' : 'last call'}: ${report.hits}/${report.total} tested on ${report.day} | ${report.summary}`);
console.log(`by session: ${record.paired.both} scored by both | map better ${record.paired.mapBetter}, $5 better ${record.paired.roundBetter}, tied ${record.paired.tied} | sign test p ${record.paired.p}`);
console.log(`by size: big days (>= 1 typical) ${record.bySize.big.hits}/${record.bySize.big.total} vs $5 ${record.bySize.big.nullHits}/${record.bySize.big.nullTotal} over ${record.bySize.big.sessions} | normal ${record.bySize.normal.hits}/${record.bySize.normal.total} vs $5 ${record.bySize.normal.nullHits}/${record.bySize.normal.nullTotal} over ${record.bySize.normal.sessions}${record.bySize.unsized ? ` | ${record.bySize.unsized} unsized` : ''}`);
console.log(`by regime: ${Object.entries(record.byRegime).map(([k, v]) => `${k} ${v.hits}/${v.total}`).join(' | ') || 'n/a'}`);
console.log(`by level: ${Object.entries(record.byLevel).map(([k, v]) => `${k} ${v.hits}/${v.total}`).join(' | ') || 'nothing scored yet'}`);
console.log(`road markers: up ${upKind || 'none'} ${upScored ? 'scoreable' : 'not scored'}`
  + (record.upMarker ? ` (${record.upMarker.marker}/${record.upMarker.known} sessions, ${record.upMarker.accel} accelerant)` : '')
  + ` | down ${downKind || 'none'} ${downScored ? 'scoreable' : 'not scored'}`
  + (record.downMarker ? ` (${record.downMarker.marker}/${record.downMarker.known} sessions)` : '')
  + (record.bothMarker ? ` | both roads unscoreable ${record.bothMarker.marker}/${record.bothMarker.known} sessions` : ''));
{
  const s = scoreableOf(entry), gi = record.goingIn;
  console.log(`scoreable tomorrow: ${s.hard.length} level(s)${s.hard.length ? ` (${s.hard.map((h) => `${h.lvl} ${h.kind}`).join(', ')})` : ''}`
    + `${s.soft.length ? ` + ${s.soft[0].lvl} pin on a RANGE day` : ''}`
    + ` | went in thin (<=1) ${gi.thin.sessions}, of which ${gi.thin.blank} scored nothing; two or more ${gi.rest.sessions}, of which ${gi.rest.blank}`);
  const sg = record.scoreableByGamma;
  if (sg) {
    const row = (t) => `${t.sessions} session(s), ${t.levels} level(s) named (${t.sessions ? (t.levels / t.sessions).toFixed(2) : '0.00'}/night), ${t.thin} thin, ${t.blank} graded blank`;
    console.log(`scoreable by gamma sign: negative ${row(sg.negative)} | positive ${row(sg.positive)}`);
  }
}
console.log(`spot ${spot} | flip ${flip} | magnet ${magnet} | netGEX ${fmtM(gex.totalGEX)}`);
console.log(`flips | api ${flip} | survivors ${flipSurvivors} | full book ${flipFullBook} | tv ${flipTV} | record ${flipRecord.hits}/${flipRecord.total} | leads IF row: ${flipLeadOK}`);
console.log(`gate ${gate?.strike} | brake ${brake?.strike} | accel ${accel?.strike} | floor ${floor?.strike} | pocket ${pocket ? `${pocket.lo}-${pocket.hi}` : 'none'}`);
console.log(`lead demotion (>=${LEVEL_MIN_TESTED} tested, losing): ${leadDemoted.length ? leadDemoted.join(', ') : 'none'}`
  + ` | up leads ${upKind || 'none'} | down leads ${downKind || 'none'}`);
// Sidecar so downstream publishers (the daily Substack note) never have to
// re-derive the map or scrape it back out of the PNG.
const sidecar = join(OUT, `${sym.toLowerCase()}_tomorrow_${stamp}.json`);
writeFileSync(sidecar, JSON.stringify({
  symbol: sym,
  asOf: new Date().toISOString(),
  forSession: sessionClosed ? 'next' : 'intraday-provisional',
  sessionClosed,
  // The session this map is actually for, off the exchange calendar rather than
  // off the clock, plus whether it closes early. The note names it when it is
  // not simply the next calendar day.
  nextSession, nextSessionShort, nextSessionIsTomorrow, calendarStale,
  spot, flip, pin, expected, expectedSources,
  regime: negGamma ? 'negative gamma' : 'positive gamma',
  netGEX: gex.totalGEX,
  expected,
  expiringShare,
  flipOnPrice,
  flips: entry.flips,
  flipRecord,
  flipLeadOK,
  // Which scored level types are currently demoted out of the IF row's lead
  // (losing record, >= LEVEL_MIN_TESTED tested). Empty on the night this shipped.
  leadDemoted,
  thinBook,
  levels: {
    ceiling: gate ? gate.strike : null,
    brake: brake ? brake.strike : null,
    accel: accel ? accel.strike : null,
    shelf: shelfLvl ? shelfLvl.strike : null,
    shelfKind: shelfLvl ? (shelfLvl.netGex >= 0 ? 'shelf' : 'trapdoor') : null,
    cushion: cushion ? cushion.strike : null,
    putWall: floor ? floor.strike : null,
  },
  branches: ifRows.map((r) => ({
    kind: r.isElse ? 'ELSE' : 'IF',
    cond: r.isElse ? `it holds ${r.cond}` : `it goes ${r.cond}`,
    rule: r.rule,
  })),
  triggers: { up: upTrigger, down: downTrigger, gapUp, gapDown, downKind, downScored, upKind, upScored,
              band: { lo: rangeLo, hi: rangeHi, width: bandWidth } },
  triggerNote,
  // What the grader will be able to check tomorrow, said before the session
  // rather than discovered after it. `hard` is the map's committed levels;
  // `soft` is the pin, which only gets scored on a RANGE day.
  scoreable: { ...scoreableOf(entry), history: record.goingIn },
  record,
  lastCall: report && !report.partial
    ? { day: report.day, hits: report.hits, total: report.total, branch: report.branch,
        untested: report.untested.length, summary: report.summary }
    : null,
  png,
}, null, 2) + '\n');

console.log(png);
console.log(sidecar);
