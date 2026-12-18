# Arya & OpenRouter LLM Architecture Map

Snapshot of where Arya (TraderLady), OpenRouter and direct LLM callers, the three Skills ecosystems, background jobs, guardrails, and evaluation loops live inside TraderMatrix (`main` at `2ded4093a`, 2026-12-18).

## At a Glance

- **Gateway**: OpenRouter (`api/v1/chat/completions`, `api/v1/audio/speech`, `api/v1/audio/transcriptions`, `api/alpha/decisions`) with multi-key rotation, provider ordering/blocking, and model fallback lists.
- **Primary Chat Model**: `CHAT_MODEL` env-driven (code default `deepseek/deepseek-v4-flash`, production running `deepseek/deepseek-v4.1-flash`).
- **Arya Tool Surface**: ~150 tool declarations trimmed per turn to 21 always-on core tools plus up to N topic groups and a `load_tools` meta-tool to keep prompt prefix caches hot (~72% cached token share).
- **Non-Arya Callers**: 30+ one-shot `openRouterChat()` callers across market intelligence, ticker analysis, studio scripts, triage bots, and outreach, plus Vespryx AI and three direct Anthropic paths.
- **Skills Layers**: Personal Arya skills & scheduled runs, Community Skills Library with automated pick scoring and Skill League, plus external MCP Agent Skill and internal repo engineering skills.

---

## 1. OpenRouter Gateway & Model Matrix

All primary LLM traffic routes through `backend/src/services/ai/openRouterClient.ts` using multi-key rotation (`OPENROUTER_API_KEY` plus backup env vars).

| Capability | Module | Endpoint | Model / Env | Key Mechanics |
|---|---|---|---|---|
| **Arya Streaming Chat** | `services/ai/openRouterClient.ts` | `/api/v1/chat/completions` | `CHAT_MODEL` (default `deepseek/deepseek-v4-flash`, prod `deepseek/deepseek-v4.1-flash`) | Gemini-shaped `generateContentStream` adapter, `OPENROUTER_PROVIDER_ORDER` pin, `OPENROUTER_PROVIDER_IGNORE` blocklist, `OPENROUTER_MODEL_FALLBACKS`, `:exacto` tool routing, stall escape pin (`4s` p90 ceiling), `stripLeakedCJK()`, hashed per-user `user` field via `AsyncLocalStorage`. Falls back to direct Gemini only if `CHAT_PROVIDER=gemini`. |
| **One-Shot LLM Helper** | `services/ai/openRouterClient.ts` | `/api/v1/chat/completions` | `CHAT_MODEL` (caller-overridable) | Non-streaming `openRouterChat()` used by 30+ callers; disables chain-of-thought reasoning on non-Gemini JSON calls; records measured `usage.cost`. |
| **Decisions Classifier (Jev)** | `services/ai/typesafeClient.ts` | `/api/alpha/decisions` | `ARYA_ROUTE_SHADOW_MODEL` (`typesafe/jev-1.13`) | Fire-and-forget post-turn probability classifier for routing telemetry (`arya-route-shadow`) and pushback stance (`arya-stance-shadow`). |
| **Best-Setups Decision** | `services/bestSetups/playWriteup.ts` | `/api/alpha/decisions` | `PLAYS_DECISION_MODEL` (`typesafe/jev-1.14`) | Separate Decisions API model for play thesis classification. |
| **Neural Voice (TTS)** | `services/ai/speechService.ts`, `aryaVoices.ts` | `/api/v1/audio/speech` | `ARYA_TTS_MODEL` (`x-ai/grok-voice-tts-1.0`) | Replaced `hexgrad/kokoro-82m` on 2026-10-18. 2,000-char sentence-boundary cap, 5 selectable voices, automatic browser `speechSynthesis` fallback on 503. |
| **Speech-to-Text (STT)** | `services/ai/transcriptionService.ts` | `/api/v1/audio/transcriptions` | `ARYA_STT_MODEL` (`openai/whisper-large-v3`) | Powers hands-free Call Mode with browser echo cancellation. 2 KB floor, 192 KB ceiling, `temperature: 0`, pinned English, maps Safari `audio/mp4` to `m4a`. |
| **Vision & Screenshot Reader** | `services/ai/aryaVision.ts`, `screenshotReader/reader.ts` | `/api/v1/chat/completions` | `ARYA_VISION_MODEL` (prod `deepseek/deepseek-v4.1-flash`) | Forces `data_collection: 'deny'`, skips text provider pins/fallbacks, bills a dedicated monthly image token bucket. Optional 2-step pre-turn layout matcher & example-guided trade-row transcriber (`ARYA_SCREENSHOT_LEARNING`). |
| **Cost & Vendor Health** | `utils/aiUsageTracker.ts`, `services/vendorStatus/registry.ts` | `status.openrouter.ai/history.rss` | All tracked callers | Persists measured `usage.cost` into `ai_usage_daily` every 30 min; monitors OpenRouter status RSS. |

---

## 2. Arya Core Engine, Guardrails & vNext Stack

### Core Chat Loop & Tool Subsetting
- **Orchestrator (`services/ai/ChatService.ts`)**: Assembles a byte-identical static prefix (system prompt plus interpolated `utils/apexDoctrine.ts`) and a volatile per-turn tail (memory block, portfolio/journal/broker summaries, page context, pushback/image/skill blocks).
- **Tool Registry (`services/ai/ToolRegistry.ts`)**: ~150 declarations executed over internal `/api/agent/*` via `agentApiClient.ts`. Enforces `PREMIUM_ONLY_TOOLS`, `PREVIEW_SAFE_TOOLS`, `BROKER_TOOLS`, and brokerage log redaction.
- **Per-Turn Tool Subsetting (`services/ai/toolSubset.ts`)**: Trims ~39K tokens of raw schemas down to 21 always-on `CORE_TOOL_NAMES` plus topic groups (`gex`, `flow`, `scanners`, `broker`, `journal`, `earnings`, `macro`, `learndocs`, `chart`, `skills`) and a `load_tools` meta-tool in canonical append-only order.
- **Time & Stall Budgets (`services/ai/toolBudget.ts`)**: 100s turn budget, per-tool deadlines, 18s first-chunk deadline, forced synthesis rounds, escape-pin stall rescue, and partial flush recovery.

### Safety, Grounding & Quotas
- **Write-Tool Intent Guard (`services/ai/writeToolGuard.ts`)**: Blocks state-mutating calls (watchlists, alerts, watches, skills, theses, trade tickets, memories) unless the member's latest message explicitly asks for that action family. Third-party skill runs lock all write tools and private reads.
- **Prompt Injection Defense (`services/ai/promptSafety.ts`, `aryaAbuseLog.ts`)**: Fences untrusted payloads (`fenceUntrusted`), blocks instruction-like memories and skills, and logs abuse attempts.
- **Numeric & Rank Grounding (`services/ai/numericGrounding.ts`, `aryaGrounding.ts`, `rankClaimGuard.ts`, `webSearchGrounding.ts`)**: Verifies dollar claims, percentages, dates, x100 option contract costs, CSP collateral bases, price buckets, and ETF/underlying unit mismatches against tool results. Web search (`WEB_SEARCH_TOOL_ENABLED`) enforces 200-char citation caps.
- **Quotas (`services/ai/TokenQuotaService.ts`, `dailyTokenCeiling.ts`, `freeQuestionCap.ts`)**: Monthly text quota (600K free / 2.4M beginner / 10M premium; 0.1x weight on cache hits), top-up packs, and separate monthly image allowance buckets (1.5M / 15M / 45M).

### Arya vNext Feature Stack (F1 to F8 + Generative UI)
| Feature | Modules | Flag | What It Does |
|---|---|---|---|
| **F1 Receipts** | `aryaReceipts.ts`, `ReceiptsChip.tsx` | `ARYA_RECEIPTS` | Attaches grounding verdict, tools called with timestamps, and memory IDs used per turn. |
| **F2 Pushback Mode** | `aryaPushback.ts`, `aryaStanceLog.ts`, `aryaSettings.ts` | `ARYA_PUSHBACK` | Regex trade-intent pre-check injects gentle or full challenge prompt; Jev labels agree/challenge/neutral post-turn. |
| **F3 Memory Curation** | `memoryCuration.ts`, `memoryCurationModel.ts`, `jobs/aryaMemoryCurate.ts` | `ARYA_MEMORY_CURATE` | Nightly dreaming pass merges, rewrites, or expires stale auto-memories with per-change undo plus ChatGPT/Claude import. |
| **F4 Memory over MCP** | `mcp/public/tools/aryaMemories.ts` | Live | Exposes `get_my_arya_memories` over `/api/v1/mcp` (`mcp:account`, injection-filtered, fenced). |
| **F5 Thesis Pings** | `services/aryaTheses.ts`, `routes/aryaTheses.ts`, `jobs/aryaThesisWatch.ts` | `ARYA_THESES` | Member confirms entry/invalidation/target card; deterministic 5m quote watch sends one-shot push/DM pings. |
| **F6 Image Input & OCR** | `aryaVision.ts`, `screenshotReader/`, `routes/aryaScreenshots.ts` | `ARYA_VISION=on` | Up to 2 screenshots/turn in web chat, separate image quota bucket, correction learning, and admin review queue. |
| **F7 Read Track Record** | `aryaReads.ts`, `aryaReadsGrade.ts`, `jobs/aryaReadsGrade.ts` | `ARYA_READ_RECORD` | Silent `log_directional_read` tool records Arya's own directional bias; graded at 1d and 5d horizons vs ATR. |
| **F8 Call Mode** | `speechService.ts`, `transcriptionService.ts`, `useCallMode.ts` | `ARYA_CALL_MODE_ENABLED=true` | Hands-free voice loop with Whisper Large v3 STT, Grok TTS, and browser echo cancellation. |
| **Generative UI Blocks** | `aryaUiBlocks.ts`, `AryaUiBlocks.tsx`, `replyCard.ts` | `ARYA_UI_BLOCKS` | Validates `arya-ui` fenced JSON (`callout`, `stats`, `levels`, tables) strictly against numbers returned by tools that turn. |
| **Watches & Trade Drafts** | `services/aryaWatches.ts`, `services/aryaTrade/` | `ARYA_WATCHES_ENABLED` | One-shot chat watches (price, gamma level, earnings, contract) plus one-tap trade draft capture and broker reconciliation. |

### Transport Surfaces
- **Web Chat**: `/api/chat/*` (`routes/chat.ts`), `AIChatWidget.tsx`, `/arya`, Settings sections (`AryaBehaviorSection`, `AryaMemorySection`, `AryaScreenshotsSection`, `AryaSkillsSection`), Alerts panels (`AryaThesesPanel`, `AryaWatchesPanel`).
- **Discord Arya**: `services/ai/DiscordChatQueue.ts` + `/api/discord-chat` + `/api/agent/discord-chat`.
- **Weekly Review & Agent Chat**: `/api/arya/weekly-review` (`services/weeklyReview/`) and `/api/agent/chat` (`routes/agentChat.ts`).

---

## 3. Non-Arya OpenRouter & Direct LLM Callers

| Category | Caller ID | Module | Model |
|---|---|---|---|
| **Market & Ticker AI** | `ticker-analyze` | `routes/tickerSearch.ts` | `CHAT_MODEL` |
| **Market & Ticker AI** | `market-pulse`, `market-pulse-scheduler` | `routes/marketPulse.ts`, `jobs/marketPulseScheduler.ts` | `CHAT_MODEL` |
| **Market & Ticker AI** | `lite-today-read` | `services/ai/liteNarrate.ts` | `CHAT_MODEL` |
| **Market & Ticker AI** | `market-brief-narrative` | `services/marketBrief/narrative.ts` | `CHAT_MODEL` |
| **Market & Ticker AI** | `best-setups-play-thesis` | `services/bestSetups/playWriteup.ts` | `CHAT_MODEL` + `typesafe/jev-1.14` |
| **Market & Ticker AI** | `longterm-underwrite-report` | `services/underwrite/underwriteReport.ts` | `LONGTERM_REPORT_MODEL` / `CHAT_MODEL` |
| **Market & Ticker AI** | `wheel-highlights` | `services/wheel/wheelHighlights.ts` | `CHAT_MODEL` |
| **Market & Ticker AI** | `quant-draft-intent`, `quant-draft-vision` | `services/portfolioLab/draftDeps.ts` | `CHAT_MODEL` / vision model |
| **Market & Ticker AI** | `share-thesis-draft` | `services/share/thesisCard.ts` | `CHAT_MODEL` |
| **Market & Ticker AI** | `wire-top-stories` | `services/worldMap/wireTopStories.ts` | `CHAT_MODEL` |
| **Market & Ticker AI** | `ipo-llm-classifier` | `services/ipo/llmClassifier.ts` | `CHAT_MODEL` |
| **Market & Ticker AI** | `sam-scan` | `services/samScan.ts` | `CHAT_MODEL` |
| **Studio & Content** | `studio-story-analysis`, `studio-script` | `services/storyAnalysis.ts`, `services/studioScript.ts` | `anthropic/claude-haiku-5.5` / `CHAT_MODEL` |
| **Studio & Content** | `sunday-stories`, `sunday-stories-check` | `services/sundayStories.ts` | `anthropic/claude-haiku-5.5` |
| **Studio & Content** | `newsletter-header`, `newsletter-footer`, `feature-drop` | `jobs/generateNewsletter.ts`, `services/featureDropCampaign.ts` | `CHAT_MODEL` |
| **Ops & Triage** | `health-watchdog` | `jobs/healthWatchdog.ts` | `CHAT_MODEL` |
| **Ops & Triage** | `feedback-triage`, `widget-feedback-triage` | `services/feedbackBot.ts`, `services/widgetFeedbackBot.ts` | `CHAT_MODEL` (`google/gemini-2.5-flash-lite` for images) |
| **Ops & Triage** | `chat-sentiment`, `chat-summary` | `services/ai/chatSentiment.ts`, `services/chatSummary.ts` | `deepseek/deepseek-v4-flash` / `CHAT_MODEL` |
| **Ops & Triage** | `community-listener`, `owner-questions-classifier` | `services/communitySignals/extract.ts`, `services/ownerQuestionsClassifier.ts` | `CHAT_MODEL` / `deepseek/deepseek-v4-flash` |
| **Ops & Triage** | `outreach-scout` | `services/outreach/llm.ts` | `anthropic/claude-sonnet-5.5` / `openai/gpt-4.1` / Anthropic direct |
| **Vespryx AI** | `vespryx-ai` | `routes/vespryxAi.ts`, `services/vespryxAi/model.ts`, `openRouterModel.ts` | Anthropic `claude-sonnet-5-5` (default) or OpenRouter `deepseek/deepseek-v4-flash` (`VESPRYX_AI_PROVIDER=openrouter`, ZDR) |
| **Direct Anthropic** | `community-plays-ingest`, `watchdog-autofix`, `evalTraderLady` | `services/communityPlays/ingest.ts`, `jobs/watchdogAutofix.ts`, `scripts/evalTraderLady.ts` | `claude-opus-5-5`, `claude-haiku-4-5-20251001` |

---

## 4. The Three Skills Ecosystems

### Layer A: Member Arya Skills, House Skills & Scheduled Skills
- **Personal Skills (`services/ai/SkillService.ts`, `/api/arya/skills`)**: Up to 25 saved instruction sets per user (12,000 chars max), injection-screened on write and fenced on execution. Imported third-party skills lock write tools and private reads.
- **Built-in House Skill (`services/ai/houseSkills/oneTrade.ts`)**: "One Trade" walkthrough served with tier-specific steps (4 steps paid, 3 steps free aligned with the daily free question cap).
- **Scheduled Skills (`services/ai/skillScheduleService.ts`, `/api/arya/skill-schedules`, `jobs/scheduledSkillsDispatch.ts`)**: Dispatched every 5 minutes (`ARYA_SCHEDULED_SKILLS_ENABLED`), runs the exact `ChatService` path, bills the member's own monthly quota, delivers via Discord webhook, Discord DM, or web push, and auto-disables after 5 consecutive real failures.

### Layer B: Community Skills Library, Scoring & Skill League
- **Library CRUD & Moderation**: `services/skillLibrary/`, `/api/skills`, `/api/admin/skills`, `/api/v1/skills`, and public MCP tools in `mcp/public/tools/skills.ts`. Frontend at `/skills` and `/admin/skills`.
- **Automated Scoring & League**: `services/skillScoring/` (`runner.ts`, `extractPicks.ts`, `validatePicks.ts`, `outcomes.ts`, `stats.ts`) and `services/skillLeague/league.ts` (`/api/skill-league`). Runs enrolled library skill versions at 15:30 ET in headless mode (`SKILL_SCORING`), extracts structured picks, and stamps 5-day and 10-day returns at 17:45 ET.

### Layer C: External Agent Skill & Repo Engineering Skills
- **Customer Agent Skill**: `frontend/public/skills/tradermatrix/SKILL.md`, kept in sync with the `/api/v1/mcp` tool count via `mcpPublicToolSurfaces.test.ts` and the `mcp-sync` skill.
- **Internal Repo Skills & Agents**: 22 engineering and ops skills in `.claude/skills/` plus 17 role prompts in `.claude/agents/`, backing the `/admin/agents` queue (`agent_runs`, domains, guilds, lenses).

---

## 5. Background Processes, Evals & Quality Loops

### Scheduled Jobs (ET Timezone)
| Job | Cadence | Registry / File | Role |
|---|---|---|---|
| `arya-watches-eval` & `-extended` | 5m | `discordAlertsRegistry.ts` / `jobs/aryaWatchesEval.ts` | Evaluates standing price, gamma level, earnings, and contract watches. |
| `arya-thesis-watch` | 5m (RTH) | `discordAlertsRegistry.ts` / `jobs/aryaThesisWatch.ts` | Checks confirmed member theses against live quotes (no LLM). |
| `arya-trade-reconcile` | 15m | `jobs/aryaTradeReconcile.ts` | Reconciles awaiting one-tap trade drafts with synced broker rows. |
| `scheduled-skills-dispatch` | 5m | `coreScheduledJobsRegistry.ts` / `jobs/scheduledSkillsDispatch.ts` | Executes due member-scheduled Arya skills via `ChatService`. |
| `skill-scoring` & `-stamp` | 15:30 & 17:45 ET | `coreScheduledJobsRegistry.ts` / `jobs/skillScoring.ts` | Runs enrolled library skills and stamps entry/5d/10d returns. |
| `arya-reads-grade` | 17:20 ET weekdays | `signalSyncRegistry.ts` / `jobs/aryaReadsGrade.ts` | Grades declared directional reads at 1d and 5d against ATR with split guards. |
| `arya-memory-curate` | 03:21 ET daily | `coreScheduledJobsRegistry.ts` / `jobs/aryaMemoryCurate.ts` | Curates stale/dense auto-memories with strict validation and undo rows. |
| `arya-transcripts-prune` | 03:33 ET daily | `coreScheduledJobsRegistry.ts` / `jobs/pruneAryaTranscripts.ts` | Enforces 90-day transcript retention. |
| `arya-monthly-digest` | 1st of month 09:00 ET | `discordAlertsRegistry.ts` / `jobs/aryaMonthlyDigest.ts` | Proactive monthly coaching digest (`ARYA_MONTHLY_DIGEST_ENABLED`). |
| `healthWatchdog` (`checkAryaTurns`) | 2m | `jobs/healthWatchdog.ts` / `services/ai/aryaTurnHealth.ts` | Pages ops on error bursts (3+ fails in 15m across 2+ members) and runs LLM log triage. |
| AI Cost Rollup | 30m | `coreScheduledJobsRegistry.ts` | Flushes `aiUsageTracker` totals into `ai_usage_daily`. |

### Evals & Daily Quality Loop
- **Fixture Eval Harness (`backend/src/eval/arya/`)**: Replays `cases/{common,long,adversarial}.jsonl` through the real `ChatService` loop against captured market fixtures (`run.ts`, `capture.ts`, `dietCompare.ts`, `baseline.json`).
- **Blocking CI Workflow (`.github/workflows/arya-eval.yml`)**: Runs weekly Mondays, on PRs labelled `run-arya-eval`, or via manual dispatch (~$0.15/run). Fails if grounding, tool selection, answer shape, or reply length drop more than 5pp below baseline, or on availability-claim or >2% infra failures. Persists to `/admin/monitoring/arya-evals`.
- **Manual Eval Scripts**: `scripts/sycophancyEval.ts`, `scripts/evalAryaScreenshots.ts`, `scripts/aryaFailuresDigest.ts`.
- **Daily Operating Loop (`reference/loops/arya.md`)**: Tracks rolling 7-day quality metrics (as of 2026-12-18: 526 turns, 1.3 real failures per 100 turns, 14.2s p95 latency, 0 stalls, 72.6% cached token share, 100% `deepseek-v4.1-flash`).
