# Decode: LongYield (longyield.substack.com)

## Profile
Anonymous macro/equities research pub (byline is just "LongYield"), live ~3 years (Substack profile shows a 2023-08 creation date), publishing "Business Deepdives," "Earnings Calls Summaries," and "Economic Reports" at a near-daily to 2x/day clip. $7/mo or $70/yr, with an optional "Founding Member" tier (min $50/yr, suggested $150/yr). ~386-444 subscribers per third-party trackers (Substack profile, reletter.com) — small but the brief's "rising on the leaderboard" tracks with the cadence. Pricing/about-page data via public `/about` JSON; no login used.

**Free-vs-paid:** of the 5 target posts, free preview averages ~28% of wordcount (866-1102 of ~3000-3900 words) on 4 of them; the solar post is an outlier at just 11% free (657 of 5974 words). No table-of-contents block exists as a UI element, but every post states its own roadmap in plain prose up front ("this piece does three things…", "walks that question across the five places it bites hardest…") — that roadmap sentence functions as a free TOC. Checked the full archive back to 2026-09-20 (60 posts, paginated via the public `/api/v1/archive` cursor): every single post is `audience: only_paid`. There are no older free posts to use as a decoder ring, and no public Notes/X/Twitter presence turned up in search — this pub decodes purely off its own free-preview text, images, and stat cards.

**Distinct house trait:** every post carries an explicit disclaimer — "this is analysis, not investment advice, no recommendations, no price targets, no forecast of market direction." That is a real constraint on the decode: this is not a ticker-alert newsletter hiding entries/stops/targets. It is long-form research hiding *depth and connective analysis*, mostly on names and numbers it has already partly named for free.

---

## 1. The Inflation Trap: What if Interest Rates Have to Stay Higher for Much Longer?
2026-11-11 · https://longyield.substack.com/p/the-inflation-trap-what-if-interest
Hidden: ~2187 of 3053 words (71%)

- **CONFIRMED** (from free stat cards/chart, not paywalled): Oct CPI +0.4% m/m; Fed funds 3.75-4.00%; 10-year ~5.0%; 30-year mortgage ~7.2%; federal net interest ~$1.1T (now above the defense budget); Shiller CAPE ~39-40. The free part already hands over every headline number — the paywall is selling connective narrative, not data.
- **CONFIRMED** structure: author states the piece "walks that question across the five places it bites hardest: equity valuations, housing affordability, the federal government's own borrowing, private equity and private credit, and the leveraged AI infrastructure build." Section 3 ("Was zero the anomaly?") is the paywall cut point — sections on housing, borrowing, PE/credit, and AI buildout are entirely hidden.
- **LIKELY**: housing section names homebuilders (DHI/LEN/PHM/NVR class) and/or mortgage REITs, arguing 7%+ rates keep affordability broken regardless of a December hike.
- **LIKELY**: federal borrowing section expands the $1.1T net-interest figure into a "crowding out" argument — bigger auction sizes, term premium, possibly a foreign-buyer-retreat angle.
- **LIKELY**: PE/private-credit section flags floating-rate BDCs (Blue Owl, Ares, Blackstone credit arms) as the squeeze point — this pub covered Oracle/CoreWeave credit-spread stress in its Nov 9 post, so expect a cross-reference.
- **GUESS**: given the blanket "no forecast of market direction" disclaimer, there is likely no bull/bear verdict at all — the hidden content is a risk-scenario map, not a call.
- No ticker/trade to check "since" — it's a rates framework piece, not a position.

## 2. Anthropic's $1 Trillion IPO: The Most Expensive Test of AI Economics
2026-11-10 · https://longyield.substack.com/p/anthropics-1-trillion-ipo-the-most
Hidden: ~2035 of 2940 words (69%)

- **CONFIRMED** (free stat cards): FY2025 revenue $4.6B (from $386M in 2024); Q3'26 annualized run-rate ~$67.8B; aggregate compute commitments ~$895B; cash + short-term investments $131.8B; last private valuation (Series H) ~$965B; filed IPO price range $70-78/share. Free quarterly-revenue chart confirms the ramp (Q1'25 $0.4B → Q3'26 $17.0B). Free text: net loss >$100B described as "almost entirely not a cash loss"; revenue mix 79% consumption/API vs 21% subscription; 44% of revenue via AWS/Google cloud marketplaces; Goldman/Morgan Stanley lead a 22-firm syndicate; pricing ~Nov 18, trading starts ~Nov 19; $26B private placement from Google/Nvidia/Microsoft/AMD/Broadcom/Micron/TSMC.
- Section 3 ("The margin mirage") is the cut point.
- **LIKELY**: the hidden valuation model divides the $895B compute commitment against the ~$67.8B run-rate (≈13x) and against the $131.8B cash pile, to argue a large forward financing gap independent of the IPO proceeds (~$90B combined raise).
- **LIKELY**: implied-multiple math at the offering price: ~15x the Q3 annualized run-rate, ~29x TTM revenue (~$35.3B stated in free text) — likely benchmarked against hyperscaler cloud multiples.
- **LIKELY**: explains the >$100B net loss as non-cash — most plausible driver is stock-based comp / warrant-revaluation tied to the compute-supplier equity deals, not operating cash burn.
- **LIKELY**: flags circularity explicitly — Google/Nvidia/Microsoft/AMD/Broadcom are simultaneously suppliers, customers, and now IPO private-placement investors — on top of the disclosed "we used Claude to help write this" conflict.
- **GUESS** verdict: "defensible only if hyperscaler capex and compute pricing hold," not a buy/sell call (house disclaimer again).
- Since: not yet tradeable — pricing targeted ~Nov 18, first trade ~Nov 19, so as of today (Nov 11) there is no post-IPO tape to check.

## 3. What It Takes to Build an AI Agent: The Hardware Supply Chain, Company by Company
2026-11-10 · https://longyield.substack.com/p/what-it-takes-to-build-an-ai-agent
Hidden: ~2559 of 3581 words (71%)

- **CONFIRMED**: the free stack-diagram image already names essentially every ticker in the piece, layer by layer — Compute: Nvidia, AMD, Broadcom, Marvell, SK Hynix, Micron, Arm. Interconnect: Broadcom, Arista, Nvidia, Coherent, Marvell/Lumentum. Chip manufacturing: TSMC, Amkor, ASE, Ibiden, AT&S ("packaging is the 2026 bottleneck"). Upstream tools: ASML, Applied Materials, Lam Research, KLA, Synopsys, Cadence. Facility: Vertiv, Eaton, Equinix, Digital Realty, CoreWeave. Electricity: Constellation, Vistra, Oklo. Free stat cards add the framing ("1 company" = TSMC near-monopoly, "1 tool" = ASML EUV, "3 makers" of HBM, "2 design houses" = Broadcom/Marvell, packaging = binding constraint, power = the real cap). This is the one post where the paywall is NOT hiding new names — almost the whole universe is already free.
- Section 3 ("The supporting processors: CPUs and the Arm royalty") is the cut point.
- **LIKELY**: the Arm section argues Arm Holdings (ARM) collects a per-chip royalty regardless of who wins the GPU/XPU race — the "toll booth" thesis.
- **LIKELY**: closing section argues the shift from training to inference moves value toward networking/power/memory-bandwidth suppliers (Broadcom, Marvell, Vertiv, Eaton, utilities) and away from pure GPU scarcity premium — i.e., training favors Nvidia, inference broadens the winner set.
- **LIKELY**: hidden text fleshes out dollar specifics already gestured at for free (e.g., the Broadcom-Google TPU 2031 agreement and Anthropic's 3.5GW TPU access via Broadcom, already stated free) plus backlog/contract figures for Vertiv, Digital Realty, Equinix, Oklo.
- No single ticker call to verify; this is an education/map piece.

## 4. AI Valuations After the Rout: Have They Become Cheap, or Is the Bubble Blowing Up?
2026-11-09 · https://longyield.substack.com/p/ai-valuations-after-the-rout-have
Hidden: ~2780 of 3882 words (72%)

- **CONFIRMED** (free stat cards + text): Nvidia down ~24% from its October high ($234 close Oct 2, $239 Oct 6, to $181.60 on Nov 5, -9.26% that day), ~$1.4T of Nvidia market cap erased; Nvidia forward P/E compressed to ~13-15x (vs S&P ~18-20x); Shiller CAPE ~39-40 vs 44.2 in 1999; Mag7 ~34% of S&P market cap vs ~26% of its earnings; 2026 hyperscaler capex ~$700B midpoint. Also in free text: AMD -17.3%, Broadcom -10.4%, Marvell ~-16-17% on Nov 5; SOX -11.5 to -12%; Nasdaq -5.5% (correction, >10% off highs); VIX +~70%; credit-market stress flagged on Oracle and CoreWeave CDS spreads; IMF/Bank of England/Michael Burry warnings cited.
- Cut point is mid-paragraph on Nvidia's forward multiple, right as the "layer by layer" walk begins.
- **LIKELY**: hyperscaler section leans on this same pub's own late-Oct earnings deep-dives (Azure +48%, Amazon FCF to -$42B, Alphabet capex outrunning cash flow — all separate posts already in the archive) as supporting evidence.
- **LIKELY**: AI-native software section names richly-multiple names (Palantir-type comps) as the "priced for perfection" cohort, contrasted with cheaper chip hardware multiples.
- **LIKELY**: neocloud section expands the CoreWeave/Oracle credit-spread blowout into specific bps/leverage figures — "credit flashed stress before equities did" is the explicit free-text thesis, so the hidden part is the supporting numbers.
- **LIKELY** verdict (again hedged by "no view on where stocks go next"): something like "Nvidia's multiple looks defensible on current estimates; the real risk sits in hyperscaler capex-to-cash-flow and neocloud leverage, not chip pricing."
- **Since (checked today via live TDPro data, Nov 11):** NVDA is back in a positive-gamma regime with its flip near $170.84 and spot running ~3-7% above that (implying roughly $176-183) — i.e., stabilized to modestly higher since the Nov 5 $181.60 close, consistent with the piece's "not obviously a bubble on the earnings" read holding up one week later. FSLR (named in post 5) likewise sits near its $180 apex level, in-line with its post-rally range.

## 5. Solar Stocks Jumped 10% on a Blue Wave. The Votes to Bring Back the Credits Don't Exist.
2026-11-05 · https://longyield.substack.com/p/solar-stocks-jumped-10-on-a-blue
Hidden: ~5317 of 5974 words (89% — the deepest paywall of the five)

- **CONFIRMED** (free ledger + chart): Nov 4 premarket/intraday moves — Hanwha Solutions (Qcells) +18.6% (Seoul close), Sunrun +10%, First Solar +9.4%, Enphase +7.6%, Ørsted +7%, Vestas +5%, EDP Renewables +4.4%, NextEra +2.2%; TAN ETF +3% in extended trading. Thesis stated in full in the free "ledger in five lines": the rally priced lower political risk, not restored subsidies; a veto override needs 67 Senate/290 House votes, Democrats have ~54-56/~258; First Solar's 2026 guidance leans on ~$2.13B of 45X manufacturing credits (~80% of adjusted EBITDA) — protectable but not expandable by this Congress; the real near-term levers are trade policy (Dec 4 import price floors, Dec 31 Treasury foreign-content tables, a vacated IRS construction-start rule) and an unchanged Dec 31, 2027 construction hard-stop.
- Section "01 · The tape" cuts off mid-quote from Barclays' Peter Crampton; the "01" numbering implies at least a "02," "03"… per-name breakdown follows.
- **LIKELY** (high confidence — the free ledger is effectively the TOC): each named mover gets matched to the specific revenue line a veto-bound Congress can touch — First Solar to the 45X credit (protect-only, trade-policy upside the real lever); Sunrun/Enphase to the residential 25D/30%-homeowner credit (same protect-not-restore logic, likely flagged as the most overbought on a "subsidies are back" misread since that credit is the one furthest from reachable); NextEra as the "correctly priced" name (+2.2% because its utility-scale PTC exposure is already diversified/hedged); Vestas/Ørsted/EDP Renewables as the least-justified movers (US tax-credit politics barely touch European order books); Hanwha/Qcells as the one name whose rally has a real near-term catalyst — US trade protection (tariffs, Dec 4 import floor), not subsidy restoration.
- **LIKELY**: a dated catalyst calendar (Dec 4, Dec 31 x2, ongoing IRS litigation) presented as the actual tradeable sequence over the next ~14 months, as previewed free.
- **GUESS** at a working verdict: fade the "subsidies are back" repricing in RUN/ENPH/Vestas/Ørsted, treat the trade-policy dates as the real catalysts, and treat Hanwha/First Solar as the names with an actual near-term lever. This post carries the house disclaimer less prominently in the free text than the other four, so there's a slightly higher chance this one leans more concretely than usual — flagged as GUESS, not CONFIRMED.
- **Since (checked today via TDPro):** FSLR spot near $180 (apex level, stable); RUN now trading near $9 (nearest apex level below spot); ENPH near $28 (right at its gamma flip) — all three have given back most of the initial pop and sit well off the +7.6-10% premarket spike, which is directionally consistent with the piece's own "by Thursday a good part of it was gone" line in the free text.

---

## How their paywall sells
1. **Give away every number, hide the connective tissue.** Stat cards and charts in the free preview hand over the hard data (revenue, CPI, compute commitments, drawdown %) — the reader already has the "what." The paywall sells the "so what": the model, the cross-company comparison, the multi-step argument.
2. **State the roadmap, cut mid-argument.** Every post previews its own outline in plain prose ("this piece does three things…", "the five places it bites hardest…") then cuts at the start of the next section — you know exactly how much you're missing, which sharpens the itch to pay.
3. **Anchor on a name you already recognize, then withhold the comparison set.** Post 3 names literally every ticker in the stack for free; what's hidden is the comparative judgment across them (who actually captures the margin).
4. **Use disclaimers as a credibility signal, not a hedge.** "No recommendations, no price targets" repeated on every post reads as rigor (vs. typical stock-tip paywalls) and justifies a higher price for "analysis" positioning rather than "alpha."
5. **Vary the tease ratio by story type.** Fast-reacting event pieces (the solar/election post) get a much thinner free slice (11% vs. the ~28% norm) — when the free ledger alone could satisfy a skimmer, they cut deeper to force the subscribe.

## Decode score
Roughly 30-35% of the paid value recovered — most hard numbers and company names were already in the free previews/images, but the actual valuation math, per-company verdicts, and the solar post's name-by-name calendar remain LIKELY/GUESS inference, not CONFIRMED.
