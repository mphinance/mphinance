# Merged MUR Documentation


## File: CLAUDE.md

# IBKR Trading Infrastructure

> **🔴 STOP — READ CONTINUITY.md FIRST.**
> The `mmr` repo (cloned at `./mmr/`) is the trading platform. Do not rebuild
> trading infrastructure (proposals, risk gates, sizing, backtesting) — mmr has it.
> New code goes in `mur/` only. Follow `MUR_IMPLEMENTATION_PLAN.md` in order.
> If you haven't read CONTINUITY.md yet, do it NOW before writing any code.

## What This Is

Automated IBKR (Interactive Brokers) trading gateway running on a dedicated Proxmox VM (`192.168.2.125`). Uses the TWS Socket API via `gnzsnz/ib-gateway` Docker container, with a Python FastAPI bridge exposing HTTP/JSON endpoints for downstream consumers (Rust scanner, AI agents, scripts). The trading platform is **mmr** (Make Me Rich) — being extended into **MUR** (Make Us Rich) for swarm signal ingestion.

## Architecture

```
Chromebook (source)  ──rsync──▶  IBKR VM (192.168.2.125)
                                  ├─ Docker: ib-gateway (TWS socket :4001)
                                  └─ Systemd: bridge.py (HTTP :8765)
```

- **Gateway:** `ghcr.io/gnzsnz/ib-gateway:stable` — IBC-automated login, VNC for 2FA
- **Bridge:** `bridge.py` (FastAPI) — translates HTTP → ib_async socket calls
- **Client library:** `ibkr_client.py` — full async Python wrapper (accounts, positions, snapshots, options, orders, PnL)

## Key Files

| File | Purpose |
|---|---|
| `CONTINUITY.md` | **READ FIRST** — strategic decisions, architecture, rules |
| `MUR_IMPLEMENTATION_PLAN.md` | Step-by-step build plan — follow in order |
| `mmr/` | **THE PLATFORM** — 80+ CLI commands, proposals, risk, sizing, backtest |
| `mmr/CLAUDE.md` | mmr documentation (63KB reference) |
| `mur/` | NEW MUR code — signal ingest, reputation, Discord listener |
| `ibkr_client.py` | Core async client library (ib_async wrapper) |
| `ibkr-gateway/bridge.py` | FastAPI HTTP bridge for Rust/external consumers |
| `ibkr-gateway/compose.yaml` | Docker: ib-gateway + noVNC sidecar |
| `ibkr-gateway/ibkr-bridge.service` | Systemd unit for bridge daemon |
| `ibkr-gateway/test_connection.py` | Socket API smoke test |
| `.env.ibkr` | Credentials (gitignored) |
| `docs/IBKR-INFRASTRUCTURE.md` | Full infrastructure documentation |
| `docs/subscriber-setup-guide.md` | Substack article for subscribers |
| `src/main.rs` | Rust CLI entry point (Scan, EodClose) |
| `src/scanner.rs` | Rust 0DTE/Weekly concurrent scanner |
| `src/bridge.rs` | Rust HTTP client for bridge.py |
| `src/engine.rs` | Signal evaluation & execution engine |
| `src/universe.rs` | CBOE universe manager & expiration classifier |
| `src/display.rs` | Terminal UI/CLI formatting |

## Bridge API (http://192.168.2.125:8765)

```
GET /health                                    → {status, connected}
GET /snapshot/{symbol}                         → {bid, ask, last, volume, ...}
GET /options/{symbol}/{expiry}                 → {expirations, strikes}
GET /option/{symbol}/{expiry}/{strike}/{right}  → {bid, ask, greeks, ...}
GET /account                                   → {NetLiquidation, BuyingPower, ...}
GET /positions                                 → [{symbol, position, avgCost}, ...]
GET /pnl                                       → {dailyPnL, unrealizedPnL, realizedPnL}
```

## Remote VM Access

- **SSH:** `ssh ibkr` (ProxyJump through jupiter)
- **Deploy:** `rsync -avz --exclude='.git' --exclude='tws_settings/' --exclude='venv/' ibkr/ ibkr:~/ibkr/`
- **Restart gateway:** `ssh ibkr "cd ~/ibkr/ibkr-gateway && docker compose up -d --force-recreate"`
- **Restart bridge:** `ssh ibkr "sudo systemctl restart ibkr-bridge"`
- **VNC (2FA):** `ssh -f -N -L 5900:localhost:5900 ibkr && xtigervncviewer localhost:5900` (password: `ibkr2026vnc`)

## Credentials

- **IBKR user:** `mphinance` (pending swap to `mphinance-api`)
- **Account:** U23401712
- **VNC password:** `ibkr2026vnc`
- **Passwords with # or % MUST be quoted** in `.env.ibkr`

## Important Rules

1. **Never commit `.env.ibkr`** — it's gitignored for a reason
2. **Gateway is TWS socket (port 4001)** — NOT Client Portal REST (port 5000)
3. **2FA is one-time** — IBC handles daily restarts via AUTO_RESTART_TIME
4. **Bridge runs as systemd** — `ibkr-bridge.service`, auto-restarts on crash
5. **Legacy files exist** — `ibkr-gateway/ibkr_client.py` and `ibkr_monitor.py` are from the old IBeam setup. The real client is `ibkr_client.py` in the project root.
6. **Test before trading** — always run `test_connection.py` after gateway restart

## Deprecated (do not use)

- `ibkr-gateway/ibkr_client.py` — old IBeam REST client, replaced by root `ibkr_client.py`
- `ibkr-gateway/ibkr_monitor.py` — old IBeam keepalive, IBC handles this now
- Any reference to IBeam, port 5000, Client Portal REST API, or PyOTP


## File: CONTINUITY.md

# IBKR Project — CONTINUITY.md
*Last updated: 2026-05-06 22:14 CDT*

---

## 🔴 CRITICAL STRATEGIC DECISION — READ THIS FIRST

> **mmr (https://github.com/9600dev/mmr) IS the platform.**
> Cloned at `/home/mph/Michael/algo/ibkr/mmr/`
> DO NOT build new trading infrastructure. USE mmr.

MUR is the intelligence layer ON TOP of mmr. It feeds signals IN via RPC.
It never touches orders, risk, or position sizing directly.

---

## ✅ CURRENT STATE — FULLY DEPLOYED (as of 2026-05-06)

### MUR Services on IBKR VM
- `mur-ingest.service` — FastAPI signal ingest, port 8766 (**status: deployed**)
- `mur-swarm.service` — 3-LLM evaluation swarm (**status: deployed**)
- Both services configured in `/home/mph/Michael/mur-ingest.service` and `mur-swarm.service`

### ZeroClaw (on IBKR VM)
- Version: v0.7.4, running as systemd user service (`zeroclaw.service`)
- Gateway: `http://127.0.0.1:42617`
- Discord: ✅ configured with CORRECT token from `env_discord`
- Skills installed: `discord-moderator`, `web-researcher`, `code-reviewer`, `mur-trading`
- Memory: SQLite, auto-save on
- Model: anthropic/claude-sonnet-4.6 via OpenRouter

### GitHub
- Repo: `mphinance/mur` (private)
- Collaborators invited (pending acceptance): avorojeykin, StocksMate, 1shesh1, tyler-johnson, TerrifiedofAI

### Syncthing
- Local ↔ IBKR bidirectional sync for `~/.zeroclaw/workspace/skills`
- Both services running as user systemd services
- Local device ID: `SXXCETL-DEGZGDQ-IF573LQ-CZJZW3B-C6VXHFA-UCUQRPW-P3Z5R54-JBZE3QN`
- IBKR device ID: `XDDRYPE-DYSVS2M-WJOYSXQ-YODQF4N-FYREKLV-ID6RXQ4-7ZML5VL-WZRRRQM`

---

## 🔴 DO TOMORROW FIRST

### 1. Discord Bot — Enable Privileged Intents (2 min)
The ZeroClaw Discord bot connects but crash-loops. Root cause: missing intents.

**Fix:**
1. https://discord.com/developers/applications → select bot → **Bot** tab
2. Enable **Message Content Intent** (+ Server Members Intent)
3. Save — ZeroClaw auto-reconnects, no restart needed

### 2. IV/Leverage Routing Layer
Add VIX-aware instrument selection to `signal_engine.py`. This is the next
major alpha unlock — direction of stock doesn't matter, only the regime.

```python
VIX_REGIME_MAP = {
    "low":    {"bull": "TQQQ", "bear": "SQQQ"},   # VIX < 20
    "normal": {"bull": "QQQ",  "bear": "PSQ"},    # VIX 20-25
    "high":   {"bull": "QQQ",  "bear": "SQQQ"},   # VIX > 25
}
```

**IV Crush signal type (separate):**
- Trigger: earnings passed <24h, IV dropped >30%
- Action: buy 2x bull sector ETF at open, hold 1-3 days
- Exit: before next catalyst or IV spike
- Earnings calendar skill already exists in skills/

**Files to touch:**
- `mur/signal_engine.py` — VIX routing + IV crush signal type
- `mur/vix_engine.py` — expose numeric VIX from `get_regime()`
- `mur/swarm/evaluator.py` — pass leveraged instrument to mmr proposal

### 3. OpenClaw Cleanup (local)
OpenClaw is removed from local. But `~/.openclaw/openclaw.json` is still open
in editor. Decide if you want to fully remove that dir too.

---

## Architecture (current)

```
Signal Sources → mur/ingest_api.py (port 8766)
                      ↓ RPC port 42001
                    mmr platform
                      ↓
                  IB Gateway (Docker, port 4001)
```

Signal flow:
- Ghost screener / community / Discord → `POST /mur/signal`
- ingest_api validates, calls mmr RPC, falls back to `.signal_queue/` on disk
- swarm/evaluator.py: 3 LLM agents vote, reputation-weighted
- mmr handles risk gates, position sizing, execution

---

## Infrastructure

| Service | Host | Port | Notes |
|---------|------|------|-------|
| IB Gateway | IBKR VM | 4001 (live), 4002 (paper) | Docker: gnzsnz/ib-gateway |
| bridge.py | IBKR VM | 8765 | Rust scanner ↔ IB Gateway only |
| mur-ingest | IBKR VM | 8766 | FastAPI signal receiver |
| mmr RPC | IBKR VM | 42001 | trader_service |
| ZeroClaw | IBKR VM | 42617 | Gateway, requires pairing |
| Syncthing | Both | 8384 | Skills sync |

- **SSH**: `ssh ibkr` (ProxyJump through jupiter)
- **VNC**: `ssh -f -N -L 5900:localhost:5900 ibkr && xtigervncviewer localhost:5900`
- **VNC password**: `ibkr2026vnc`
- **IBKR account**: mphinance / U23401712

## Discord Bots — TWO SEPARATE BOTS
- **MUR signal reader** (discord-pulse, reading trading community signals)
  - Token in: `/home/mph/Michael/algo/ibkr/env_discord`
  - Used by: MUR ingest pipeline to read signals from Discord
- **ZeroClaw bot** (command & control interface)
  - Token in: `~/.zeroclaw/config.toml` on IBKR VM
  - Came from OpenClaw secrets migration
  - Still crash-looping → needs Message Content Intent enabled in Discord Dev Portal
  - **DO NOT** use the env_discord token for ZeroClaw — they are different apps

---

## Rules (every session, every model)

1. **mmr is the platform** — do not rebuild risk/orders/proposals/sizing
2. **New code in `mur/` only**
3. **Compile nothing locally** — use `ssh ibkr` for any Rust builds
4. **Never `rsync --delete` to production** — append only, confirm targets
5. **ingest_api.py** uses shared RPC client via FastAPI lifespan — do not revert to per-request connections


## File: MUR_IMPLEMENTATION_PLAN.md

# MUR Implementation Plan — Follow In Order, Do Not Skip

> **BEFORE DOING ANYTHING**: Read CONTINUITY.md. mmr is the platform. Do not rebuild.

---

## Phase 1: Get mmr Running on the IBKR VM

**Goal**: mmr connects to IB Gateway and responds to CLI commands.
**Estimated effort**: 1-2 sessions.

### Step 1.1: Install mmr dependencies on the VM

```bash
# SSH to IBKR VM
ssh ibkr

# Install Python 3.12+ if not present
python3 --version  # need 3.12+
# If < 3.12:
sudo add-apt-repository ppa:deadsnakes/ppa
sudo apt install python3.12 python3.12-venv python3.12-dev

# Create mmr virtualenv (separate from bridge.py's venv)
cd ~/ibkr/mmr
python3.12 -m venv .venv
source .venv/bin/activate

# Install mmr dependencies
pip install -r requirements.txt
# If requirements.txt doesn't exist, mmr uses poetry:
pip install poetry
poetry install
```

### Step 1.2: Configure mmr to connect to IB Gateway

mmr needs to know where IB Gateway is. It uses `ib_async` on port 4001/4002.

```bash
# Check mmr's config location
grep -r "host" mmr/trader/common/config.py | head -5
grep -r "4001\|4002\|TWS_PORT\|GATEWAY_PORT" mmr/ --include="*.py" | head -10

# mmr uses environment variables or a config file.
# Read mmr/CLAUDE.md to find the exact config format:
head -200 mmr/CLAUDE.md | grep -A5 -i "config\|setup\|connect"
```

**IMPORTANT**: mmr and bridge.py both connect to IB Gateway via ib_async.
They MUST use different client IDs to avoid conflicts.
- bridge.py: client_id=1 (already set in .env.ibkr)
- mmr: client_id=10 (set in mmr's config)

### Step 1.3: Verify mmr works

```bash
# With IB Gateway running and market closed, test basic commands:
cd ~/ibkr/mmr
source .venv/bin/activate

# These should return JSON. If any fail, fix before proceeding.
./mmr --json status
./mmr --json portfolio-snapshot
./mmr --json positions

# Test the proposal system (paper mode):
./mmr --json propose AAPL BUY --confidence 0.7 --reasoning "Test signal"
./mmr --json proposals  # should show PENDING proposal
```

### Step 1.4: Run mmr as a systemd service

```bash
# Create service file on the VM
sudo cat > /etc/systemd/system/mmr-trader.service << 'EOF'
[Unit]
Description=MMR Trader Service
After=network.target ibkr-gateway.service
Wants=ibkr-gateway.service

[Service]
Type=simple
User=mph
WorkingDirectory=/home/mph/ibkr/mmr
ExecStart=/home/mph/ibkr/mmr/.venv/bin/python -m trader.trader_service
Restart=on-failure
RestartSec=10
Environment=IB_HOST=127.0.0.1
Environment=IB_PORT=4001
Environment=IB_CLIENT_ID=10
Environment=MMR_TRADING_MODE=paper

[Install]
WantedBy=multi-user.target
EOF

sudo systemctl daemon-reload
sudo systemctl enable mmr-trader
sudo systemctl start mmr-trader
sudo systemctl status mmr-trader
```

### Phase 1 Verification Checklist
- [ ] `mmr --json status` returns valid JSON
- [ ] `mmr --json portfolio-snapshot` shows account data
- [ ] `mmr --json propose AAPL BUY` creates a PENDING proposal
- [ ] `mmr --json proposals` lists the proposal
- [ ] mmr-trader.service is running and stays up for 5 minutes
- [ ] bridge.py still works independently (client_id conflict test)

**DO NOT proceed to Phase 2 until ALL boxes are checked.**

---

## Phase 2: Build MUR Signal Ingest API

**Goal**: A FastAPI service that accepts signal payloads and converts them to mmr proposals.
**Estimated effort**: 1-2 sessions.
**All new code goes in `/home/mph/Antigravity/tradier/ibkr/mur/`**

### Step 2.1: Create the mur directory structure

```bash
mkdir -p mur/
touch mur/__init__.py
```

### Step 2.2: Create the signal schema

Create `mur/signal_schema.py`:

```python
"""
Signal payload schema for MUR ingestion.
Validates incoming signals before converting to mmr proposals.
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Literal
from uuid import uuid4


class AuthorInfo(BaseModel):
    id: str                                    # e.g. "DiscordUser99" or "rust_scanner"
    type: Literal["HUMAN", "AI", "SCANNER"]


class RiskInfo(BaseModel):
    stop_loss: Optional[float] = None          # absolute price
    take_profit: Optional[float] = None        # absolute price
    max_loss_pct: float = 0.02                 # 2% default max loss per trade


class OptionsInfo(BaseModel):
    expiry: str                                # YYYYMMDD
    strike: float
    right: Literal["C", "P"]


class SignalPayload(BaseModel):
    schema_version: str = "1.0"
    signal_id: str = Field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = Field(default_factory=datetime.utcnow)
    ttl_seconds: int = 300                     # signal expires after 5 min

    author: AuthorInfo
    ticker: str                                # e.g. "SPY"
    direction: Literal["LONG", "SHORT"]
    confidence: float = Field(ge=0.0, le=1.0)  # 0.0 to 1.0
    time_horizon: str = "SWING"                # "0DTE", "WEEKLY", "SWING", "POSITION"

    risk: RiskInfo = Field(default_factory=RiskInfo)
    options: Optional[OptionsInfo] = None

    thesis: str                                # why this trade
    strategy_name: Optional[str] = None        # ties to backtested strategy
    group: Optional[str] = None                # sector budget group in mmr
```

### Step 2.3: Create the ingest API

Create `mur/ingest_api.py`:

```python
"""
MUR Signal Ingest API.

Accepts trading signals from Discord, AI agents, and the Rust scanner.
Converts them to mmr CLI propose commands.

Start: uvicorn mur.ingest_api:app --host 0.0.0.0 --port 8766
"""
import subprocess
import json
import time
from collections import defaultdict
from datetime import datetime, timedelta
from fastapi import FastAPI, HTTPException
from .signal_schema import SignalPayload

app = FastAPI(title="MUR Signal Ingest", version="1.0")

# Rate limiting: max 5 signals per author per hour
_rate_limit: dict[str, list[float]] = defaultdict(list)
RATE_LIMIT = 5
RATE_WINDOW = 3600  # seconds


def _check_rate_limit(author_id: str) -> bool:
    now = time.time()
    _rate_limit[author_id] = [t for t in _rate_limit[author_id] if now - t < RATE_WINDOW]
    if len(_rate_limit[author_id]) >= RATE_LIMIT:
        return False
    _rate_limit[author_id].append(now)
    return True


def _signal_to_mmr_command(signal: SignalPayload) -> list[str]:
    """Convert a SignalPayload to an mmr CLI propose command."""
    action = "BUY" if signal.direction == "LONG" else "SELL"

    cmd = [
        "mmr", "--json", "propose",
        signal.ticker,
        action,
        "--confidence", str(signal.confidence),
        "--reasoning", f"[MUR:{signal.author.id}] {signal.thesis}",
    ]

    if signal.group:
        cmd.extend(["--group", signal.group])

    if signal.risk.stop_loss:
        cmd.extend(["--stop-loss", str(signal.risk.stop_loss)])

    return cmd


@app.post("/mur/signal")
async def ingest_signal(signal: SignalPayload):
    """Accept a trading signal, validate it, and submit as mmr proposal."""

    # Check TTL
    age = (datetime.utcnow() - signal.timestamp).total_seconds()
    if age > signal.ttl_seconds:
        raise HTTPException(400, f"Signal expired ({age:.0f}s old, TTL={signal.ttl_seconds}s)")

    # Rate limit
    if not _check_rate_limit(signal.author.id):
        raise HTTPException(429, f"Rate limit: max {RATE_LIMIT} signals per hour")

    # Convert to mmr propose command
    cmd = _signal_to_mmr_command(signal)

    try:
        result = subprocess.run(
            cmd,
            capture_output=True, text=True, timeout=10,
            cwd="/home/mph/ibkr/mmr"  # mmr project root on the VM
        )
        if result.returncode != 0:
            raise HTTPException(500, f"mmr error: {result.stderr}")

        proposal = json.loads(result.stdout)
        return {
            "status": "SUBMITTED",
            "signal_id": signal.signal_id,
            "proposal_id": proposal.get("id"),
            "mmr_response": proposal
        }
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "mmr propose timed out")
    except json.JSONDecodeError:
        return {
            "status": "SUBMITTED",
            "signal_id": signal.signal_id,
            "mmr_stdout": result.stdout
        }


@app.get("/mur/health")
async def health():
    """Quick health check — verifies mmr is responsive."""
    try:
        result = subprocess.run(
            ["mmr", "--json", "status"],
            capture_output=True, text=True, timeout=5,
            cwd="/home/mph/ibkr/mmr"
        )
        return {"status": "ok", "mmr_status": result.stdout[:200]}
    except Exception as e:
        return {"status": "degraded", "error": str(e)}


@app.get("/mur/proposals")
async def list_proposals():
    """List current proposals from mmr."""
    result = subprocess.run(
        ["mmr", "--json", "proposals"],
        capture_output=True, text=True, timeout=5,
        cwd="/home/mph/ibkr/mmr"
    )
    return json.loads(result.stdout) if result.returncode == 0 else {"error": result.stderr}
```

### Step 2.4: Create requirements and service file

Create `mur/requirements.txt`:
```
fastapi>=0.110.0
uvicorn>=0.29.0
pydantic>=2.0
```

### Step 2.5: Deploy to the VM

```bash
# From local machine:
rsync -avz --exclude='.git' --exclude='target/' --exclude='__pycache__' \
  /home/mph/Antigravity/tradier/ibkr/mur/ ibkr:~/ibkr/mur/

# On the VM:
ssh ibkr
cd ~/ibkr/mur
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Test locally:
uvicorn mur.ingest_api:app --host 0.0.0.0 --port 8766

# From another terminal, test:
curl -X POST http://localhost:8766/mur/signal \
  -H "Content-Type: application/json" \
  -d '{
    "author": {"id": "test_user", "type": "HUMAN"},
    "ticker": "AAPL",
    "direction": "LONG",
    "confidence": 0.75,
    "thesis": "Testing MUR ingest pipeline"
  }'
```

### Phase 2 Verification Checklist
- [ ] `curl http://localhost:8766/mur/health` returns ok
- [ ] POST to `/mur/signal` creates an mmr proposal
- [ ] `mmr --json proposals` shows the proposal created by the ingest API
- [ ] Rate limiting works (6th request within 1 hour returns 429)
- [ ] Expired signals (ttl_seconds=0) are rejected

**DO NOT proceed to Phase 3 until ALL boxes are checked.**

---

## Phase 3: Reputation System

**Goal**: Track signal provider performance over time.
**Estimated effort**: 1 session.
**Code goes in `mur/reputation.py`**

### Step 3.1: Create reputation store

This uses DuckDB (same as mmr) to track author performance.

```python
"""
MUR Reputation Store.

Tracks signal author performance in DuckDB.
Three tiers: PROBATION → PROVISIONAL → VERIFIED.

PROBATION: first 10 signals, paper-trade only
PROVISIONAL: 10-50 signals with >55% hit rate, 25% allocation
VERIFIED: 50+ signals with >60% hit rate, full allocation
"""
import duckdb
from pathlib import Path
from dataclasses import dataclass
from enum import Enum

DB_PATH = Path(__file__).parent / "mur_reputation.duckdb"


class Tier(str, Enum):
    PROBATION = "PROBATION"       # paper only
    PROVISIONAL = "PROVISIONAL"   # 25% allocation
    VERIFIED = "VERIFIED"         # full allocation


# Tier → mmr confidence multiplier mapping
TIER_MULTIPLIER = {
    Tier.PROBATION: 0.0,     # paper trade only, no real capital
    Tier.PROVISIONAL: 0.25,  # 25% of standard size
    Tier.VERIFIED: 1.0,      # full reputation-weighted size
}

TIER_THRESHOLDS = {
    # (min_signals, min_hit_rate) to reach each tier
    Tier.PROVISIONAL: (10, 0.55),
    Tier.VERIFIED: (50, 0.60),
}


def init_db():
    con = duckdb.connect(str(DB_PATH))
    con.execute("""
        CREATE TABLE IF NOT EXISTS reputation (
            author_id VARCHAR PRIMARY KEY,
            total_signals INTEGER DEFAULT 0,
            wins INTEGER DEFAULT 0,
            losses INTEGER DEFAULT 0,
            avg_return DOUBLE DEFAULT 0.0,
            current_score DOUBLE DEFAULT 0.5,
            tier VARCHAR DEFAULT 'PROBATION',
            last_signal_at TIMESTAMP,
            created_at TIMESTAMP DEFAULT current_timestamp
        )
    """)
    con.execute("""
        CREATE TABLE IF NOT EXISTS signal_outcomes (
            signal_id VARCHAR PRIMARY KEY,
            author_id VARCHAR,
            ticker VARCHAR,
            direction VARCHAR,
            entry_price DOUBLE,
            exit_price DOUBLE,
            return_pct DOUBLE,
            outcome VARCHAR,  -- WIN, LOSS, SCRATCH
            created_at TIMESTAMP DEFAULT current_timestamp
        )
    """)
    con.close()


def get_author(author_id: str) -> dict:
    """Get or create author reputation record."""
    con = duckdb.connect(str(DB_PATH))
    result = con.execute(
        "SELECT * FROM reputation WHERE author_id = ?", [author_id]
    ).fetchone()

    if not result:
        con.execute(
            "INSERT INTO reputation (author_id) VALUES (?)", [author_id]
        )
        result = con.execute(
            "SELECT * FROM reputation WHERE author_id = ?", [author_id]
        ).fetchone()

    con.close()
    cols = ["author_id", "total_signals", "wins", "losses",
            "avg_return", "current_score", "tier", "last_signal_at", "created_at"]
    return dict(zip(cols, result))


def get_multiplier(author_id: str) -> float:
    """Get the position sizing multiplier for an author."""
    author = get_author(author_id)
    tier = Tier(author["tier"])
    return TIER_MULTIPLIER[tier]


def record_outcome(signal_id: str, author_id: str, ticker: str,
                   direction: str, entry_price: float, exit_price: float):
    """Record a trade outcome and update reputation."""
    if direction == "LONG":
        return_pct = (exit_price - entry_price) / entry_price
    else:
        return_pct = (entry_price - exit_price) / entry_price

    outcome = "WIN" if return_pct > 0.001 else ("LOSS" if return_pct < -0.001 else "SCRATCH")

    con = duckdb.connect(str(DB_PATH))
    con.execute("""
        INSERT INTO signal_outcomes (signal_id, author_id, ticker, direction,
                                     entry_price, exit_price, return_pct, outcome)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, [signal_id, author_id, ticker, direction, entry_price, exit_price, return_pct, outcome])

    # Update reputation
    is_win = 1 if outcome == "WIN" else 0
    is_loss = 1 if outcome == "LOSS" else 0
    con.execute("""
        UPDATE reputation SET
            total_signals = total_signals + 1,
            wins = wins + ?,
            losses = losses + ?,
            last_signal_at = current_timestamp
        WHERE author_id = ?
    """, [is_win, is_loss, author_id])

    # Recalculate tier
    author = dict(zip(
        ["total_signals", "wins"],
        con.execute("SELECT total_signals, wins FROM reputation WHERE author_id = ?",
                    [author_id]).fetchone()
    ))
    hit_rate = author["wins"] / max(author["total_signals"], 1)

    new_tier = Tier.PROBATION
    for tier, (min_sigs, min_rate) in TIER_THRESHOLDS.items():
        if author["total_signals"] >= min_sigs and hit_rate >= min_rate:
            new_tier = tier

    con.execute("UPDATE reputation SET tier = ?, current_score = ? WHERE author_id = ?",
                [new_tier.value, hit_rate, author_id])
    con.close()


# Initialize DB on import
init_db()
```

### Phase 3 Verification Checklist
- [ ] `reputation.get_author("test")` creates and returns a new PROBATION author
- [ ] `reputation.get_multiplier("test")` returns 0.0 (paper only)
- [ ] After 10 wins: `record_outcome(...)` promotes to PROVISIONAL
- [ ] After 50 wins: promotes to VERIFIED with multiplier 1.0
- [ ] Ingest API uses multiplier to adjust confidence before passing to mmr

---

## Phase 4: Wire Rust Scanner → mmr Proposals

**Goal**: Scanner output goes through mmr's proposal pipeline instead of direct execution.
**Estimated effort**: 1 session.

### Step 4.1: Add `--mur-mode` flag to engine.rs

In `src/engine.rs`, add a mode where instead of calling `bridge.place_order()`,
the engine POSTs to `http://localhost:8766/mur/signal` with:

```json
{
  "author": {"id": "rust_scanner", "type": "SCANNER"},
  "ticker": "SPY",
  "direction": "LONG",
  "confidence": 0.85,
  "time_horizon": "0DTE",
  "options": {"expiry": "20260505", "strike": 530.0, "right": "C"},
  "thesis": "Edge: 60/40 momentum signal validated",
  "strategy_name": "0dte_momentum",
  "group": "0dte_options"
}
```

### Step 4.2: Keep direct execution as fallback

The `--mur-mode` flag is opt-in. Without it, engine.rs continues to execute
directly through bridge.py. This allows gradual migration:

```rust
// In engine.rs:
if config.mur_mode {
    // POST to MUR ingest API → mmr proposal pipeline
    submit_to_mur(&signal).await?;
} else {
    // Direct execution (current behavior)
    bridge.place_order(&order).await?;
}
```

### Phase 4 Verification Checklist
- [ ] `cargo run -- --mur-mode` sends signals to MUR ingest API
- [ ] Signals appear as proposals in `mmr --json proposals`
- [ ] Direct mode (`cargo run` without --mur-mode) still works via bridge.py
- [ ] Round-trip test: scanner → MUR → mmr → IB Gateway (paper)

---

## IMPORTANT: What To Do When You're Stuck

1. **mmr won't install**: Read `mmr/CLAUDE.md`. It has a 63KB guide. Search it.
2. **mmr command doesn't work**: Run `mmr --help` and `mmr <command> --help`.
3. **Port conflicts**: bridge.py=8765, MUR ingest=8766, mmr trader=42001. No overlaps.
4. **IB Gateway 2FA**: Use VNC: `ssh -f -N -L 5900:localhost:5900 ibkr && xtigervncviewer localhost:5900`
5. **"Should I build a new X?"**: NO. Check mmr first. If mmr has it, use it.

---

## Files That Matter

| File | Purpose | Touch? |
|------|---------|--------|
| `CONTINUITY.md` | Strategic decisions, architecture | READ FIRST every session |
| `MUR_IMPLEMENTATION_PLAN.md` | This file — step by step build plan | Follow in order |
| `mmr/CLAUDE.md` | mmr platform documentation (63KB) | Reference, don't modify |
| `mmr/trader/` | mmr source code | DO NOT MODIFY |
| `mur/` | NEW MUR code lives here | Create and modify |
| `ibkr-gateway/bridge.py` | HTTP proxy for Rust scanner | Keep as-is |
| `src/engine.rs` | Rust execution engine | Add --mur-mode only |
| `src/scanner.rs` | Rust option scanner | Keep as-is |
| `.env.ibkr` | IBKR credentials | DO NOT LOG OR LEAK |


## File: murmuration_architecture.md

# Murmuration: The Swarm Architecture (MUR)

This document outlines the transition from a single-player automated trading system ("Make Me Rich" / `mmr`) to a decentralized, multi-agent, swarm-based intelligence loop ("Make Us Rich" / `mur`).

## 1. Core Architecture: The Three Pillars

To build MUR, we are orchestrating three distinct layers. Your existing Rust/IBKR stack already provides the execution foundation; we are now bolting on the ingestion and validation gates.

### Pillar 1: The Signal Ingestion Layer (The Swamp)
* **What it is:** The entry point for all external intelligence. This replaces a single bot making decisions.
* **Sources:**
  1. Discord Webhooks (The `#drop-alpha-here` channel where users submit ideas).
  2. Substack/Twitter sentiment scrapers.
  3. `TraderDaddy` GEX heatmaps and Gamma walls.
  4. Specialized AI Agents (e.g., your DSPy/MemGPT distillers).
* **Mechanism:** All signals must conform to the `signal_payload_spec` (see below). They hit a FastAPI ingest endpoint and are dropped into a database queue (DuckDB/ArcticDB).

### Pillar 2: The Verification Engine (The Quant Lab)
* **What it is:** The filter. No human or AI gets to trade real money just because they have a "hunch."
* **Mechanism:** 
  1. The Rust backend picks up pending proposals.
  2. The system queries `VectorBT` / `Lean` to run an instantaneous matrix backtest on the submitted logic against historical regimes.
  3. **The Gauntlet:** If the backtest yields a poor Sharpe ratio or violates max drawdown limits, the signal is `REJECTED`. If it passes, it moves to `APPROVED`.

### Pillar 3: Reputation & Swarm Execution (IBKR)
* **What it is:** The actual capital allocation.
* **Mechanism:** 
  * Every signal provider (human or agent) has a **Reputation Score**.
  * `Base Risk * Market Volatility (ATR) * Author Reputation Score = Position Size`.
  * If "DiscordUser99" has a track record of winning trades, the Rust execution engine automatically allocates a larger position size to their approved signals.
  * The trade executes via your existing Rust IBKR Bridge.

---

## 2. Signal Payload Specification

To make this work, every participant (human, bot, or agent) must speak the same language. Here is the canonical JSON schema for dropping alpha into the MUR engine.

```json
{
  "signal_id": "uuid-v4",
  "timestamp": "2026-05-05T20:00:00Z",
  "author": {
    "id": "DiscordUser99",
    "type": "HUMAN", // Can be HUMAN, AGENT, or SCRIPT
    "agent_framework": null // e.g., "DSPy", "Aider" if type is AGENT
  },
  "asset": {
    "ticker": "SPY",
    "asset_class": "EQUITY", // EQUITY, OPTION, CRYPTO
    "exchange": "SMART"
  },
  "trade_logic": {
    "direction": "LONG",
    "entry_condition": "MARKET", // Or a specific price level for LIMIT
    "confidence_score": 0.85, // 0.0 to 1.0 (How sure is the author?)
    "time_horizon": "0DTE" // 0DTE, SWING, CORE
  },
  "thesis": {
    "summary": "GEX heatmap shows strong put wall decay at 510.",
    "data_sources": ["TraderDaddy_GEX", "VIX_Term_Structure"]
  }
}
```

## 3. The Propose → Approve State Machine

Borrowed from the elegance of `mmr`, but scaled for Rust and concurrency:

1. **PENDING**: Signal received via API. Awaiting Quant Lab backtest.
2. **REJECTED**: Failed backtest (e.g., negative expectancy) OR risk management violation (e.g., sector allocation full).
3. **APPROVED**: Passed backtest. Sizing computed based on ATR and Author Reputation.
4. **EXECUTED**: Hit the IBKR bridge and filled.
5. **FAILED**: IBKR rejected the order (e.g., margin violation, hard to borrow).

## 4. Next Implementation Steps in Rust

1. **Ingest API:** Build a lightweight `POST /mur/signal` endpoint in the FastAPI/Rust bridge to accept the JSON payload above.
2. **DuckDB Queue:** Set up a local DB to store the proposals and their state transitions.
3. **The Backtest Oracle:** Connect the Rust engine to a VectorBT python worker so signals can be historically validated in under 500ms before approval.


## File: py_to_rust.md

Python Component,Rust Equivalent,Status / DIY Effort Required
== Core Backend & Networking ==,,
"fastapi, uvicorn",Axum,Direct Replacement. Industry standard async web framework. Built by the Tokio team.
python-dotenv,Dotenvy,Direct Replacement.
httpx,Reqwest,Direct Replacement. Standard async HTTP client.
beautifulsoup4,Scraper,High Parity. Uses CSS selectors for parsing.
trafilatura,Readability,"Medium Effort. The readability crate handles general article extraction, but you may need to port specific heuristics used by trafilatura if they are missing."
== Agentic MCP ==,,
"fastmcp, pydantic-ai",Rig + Official MCP SDK,"Medium Effort. Official MCP SDK provides protocol, Rig mimics some Pydantic-AI agent patterns. They aren't combined ""all-in-one"" like FastMCP yet."
google-genai,DIY via Reqwest,Low Effort. You hit their Vertex/Gemini API endpoints directly using Reqwest. Just need to define request/response structs for Serde.
== Database & Memory ==,,
sqlmodel,SeaORM,"High Parity. Closest ""productive ORM"" experience to SQLModel."
alembic,SeaORM Migrations,Direct Replacement. Built into the SeaORM ecosystem.
"psycopg2, pgvector",SQLx,Direct Replacement. SQLx is async-first and has native support for pgvector. It also checks your SQL at compile time.
== Embeddings ==,,
sentence-transformers,Candle or ONNX Runtime,Medium Effort. Rust ML is still maturing. You would likely use the candle crate (from HuggingFace) or ort (ONNX Runtime bindings) to load converted standard models.
== Background Tasks ==,,
taskiq,Apalis,"High Parity. Great async task queue supporting Redis, Postgres backends."
== Observability & Validation ==,,
logfire,Tracing,Direct Replacement. The industry standard for async logging and telemetry.
pydantic,Serde,"High Parity. Serde handles serialization/deserialization and validation at compile time, matching the core utility of Pydantic."
== Quantitative Data & Analytics ==,,
pandas,Polars,"Actually Better. Written in Rust, it’s significantly faster than Pandas for most operations."
numpy,Ndarray,High Parity. The standard for multi-dimensional arrays and linear algebra.
pandas-ta,rust-ta,Low Effort. Covers major indicators. Straightforward to implement missing ones on top of Polars series.
orjson,Simd-json,Direct Replacement. serde-json is standard; simd-json is optimized for raw speed using SIMD.
== Market Data & Charting ==,,
yfinance,yahoo-finance-rs,Direct Replacement. Basic functionality parity exists.
tradingview-ta,DIY,Medium Effort. No direct port. You would need to port the logic that fetches and parses the summary HTML/JSON.
"tradingview-screener, tvDatafeed",DIY,High Effort. No direct port. These libraries rely on reversing undocumented internal APIs and complex websocket protocols. This is the hardest part of the migration.
mplfinance,Plotters,High Parity. A powerful charting library. It can output SVGs or Bitmaps suitable for MCP visual output.


## File: misc_notes.md

Strategic Analysis of Algorithmic Trading Infrastructure and Execution Frameworks

This briefing outlines the architectural requirements for deploying high-performance algorithmic trading systems, focusing on the synthesis of containerized environments, time-series data management, and asynchronous execution protocols. For the Quantitative Systems Architect, these components represent the prerequisite for eliminating graphical dependencies and mitigating latency in cloud-native deployments.


--------------------------------------------------------------------------------


1. Foundational Infrastructure for Algorithmic Deployment

Headless containerization via the Interactive Brokers Controller (IBC) and Docker is the industry standard for maintaining 24/7 connectivity without the overhead of a GUI.

1.1 Containerized Execution Environments

The deployment utilizes a multi-channel release strategy to ensure environmental parity between development and production. Architects must note that while previous versions have a 12-week lifespan post-replacement, the update cycle for active images is frequent.

Channel	Update Frequency	Lifespan	Primary Use Case
Stable	Weekly (Sundays)	12 weeks	Production environments requiring validated reliability.
Latest	Weekly (Sundays)	12 weeks	Development and integration testing for new feature sets.
Nightly	On-demand	3 days	Experimental builds for testing advanced Gateway iterations.

1.2 Security and 2FA Automation Protocols

Automating two-factor authentication (2FA) is a critical bottleneck for cloud-resident trading bots. The "Option 2" Challenge-Response protocol is the preferred architectural choice due to its offline capabilities.

Method	Mechanism	Robustness for Automation
Mobile TWS Push	Requires notification delivery to a physical device and manual biometric/PIN entry.	Low: Dependent on IBKR server uptime and manual intervention; prone to timeout.
Challenge-Response	6-digit challenge from Gateway; 8-digit response generated by app.	High: Works entirely offline via the IBKey protocol, removing external network dependencies.

Hardware Acceleration Constraints ("Android Emulator Madness"): Automating Option 2 via an Android emulator involves significant Hypervisor-level constraints. Linode instances do not support hardware acceleration (vmx/svm), forcing the use of ARM images which results in 100% CPU utilization and system instability. DigitalOcean supports acceleration but requires higher-tier compute instances (minimum $40/month) to prevent kernel panics and emulator crashes.

1.3 Network and Connectivity Management

By default, the IB Gateway restricts API traffic to the container's loopback interface (127.0.0.1). Secure remote access requires the implementation of socat to relay TCP traffic from non-localhost interfaces to the internal Gateway port. For production, these raw, unauthenticated TCP sockets must be wrapped in SSH Tunnels to prevent exposure to the host network, ensuring data integrity and preventing unauthorized order injection.


--------------------------------------------------------------------------------


2. Market Data Architecture for Strategy Analysis

Quantitative strategies require a tiered data stack capable of handling millions of ticks with sub-millisecond query performance.

2.1 Tick Data Ingestion and Storage

High-frequency environments necessitate a columnar, time-partitioned database (e.g., QuestDB) to manage massive ingest volumes. Modern architectures utilize a multi-tier storage engine where data is ingested into a native format and eventually persisted as Parquet files.

The "Diskless" Architecture Advantage:

* Object Storage Querying: "Diskless" refers to the system's ability to query historical partitions directly from Object Storage (S3/Azure/GCP) without local disk dependencies, facilitating elastic scaling.
* Parquet Persistence: Native Parquet storage prevents vendor lock-in and allows direct access by AI/ML tools (e.g., Pandas, Polars) for backtesting, bypassing the database layer.
* Low-Latency Hardware Proximity: The architecture is designed in zero-GC Java and C++ to operate as close to the hardware as possible, eliminating traditional JVM garbage collection pauses.

2.2 Real-Time Data Normalization

The tickerdatamanager component is responsible for transforming raw reqRealTimeBars (5-second pulses) into actionable technical indicators. This normalization supports cascading views to aggregate 5-second increments into the following specific resolutions: 10s, 30s, 1m, 5m, 15m, 30m, and 1H. This multi-resolution analysis allows for simultaneous monitoring of micro-structure (tick-by-tick) and macro-trends (hourly bars).

2.3 Integration of Time-Series Databases

Architects must distinguish between general observability and high-frequency execution data:

* InfluxDB (Portfolio & Metrics): Focused on Measurements, Tags, and Fields. Optimized for portfolio monitoring and visualizing account-level health (NLV, P&L) via dashboards like Grafana.
* QuestDB (Execution & Tick Analysis): Optimized for ASOF JOINs and order book snapshots. Essential for correlating trade executions with the exact state of the market to identify slippage and liquidity trends.


--------------------------------------------------------------------------------


3. Strategic Execution and Signal Processing Mechanisms

3.1 Webhook-Driven Signal Logic

The system exposes a RESTful endpoint (POST /api/v1/signal) to ingest external triggers (e.g., TradingView). To secure this gateway, the architecture requires a Bearer token passed via the Authorization header, validated against a WEBHOOK_SECRET. All incoming signals enter a mandatory confirmation gate, requiring an administrator to manually approve the trade via a Telegram interface before the signal hits the execution engine.

3.2 Automated Position Sizing and Margin Awareness

Margin management is categorized into three distinct operational modes:

* Off: Positions are sized solely on available cash; no margin logic is applied.
* Soft: The system utilizes margin for sizing and issues alerts as account utilization approaches regulatory limits.
* Hard: High-risk enforcement where the system automatically liquidates positions upon a margin breach to protect account equity from broker-side liquidation.

3.3 Rapid Execution via Programming Frameworks

High-performance Python applications utilize the ib_async framework to handle the IBKR binary protocol via asyncio. To ensure stability during bulk data requests or high-concurrency event handling, the Java Heap size for the Gateway must be increased to a minimum of 4096 MB.

The five core components of a production-ready ib_async system are:

1. IB: The main interface for connection and lifecycle management.
2. Contract: Definitions for financial instruments (Stock, Option, Forex).
3. Order: Parameters for LMT, MKT, or STP execution.
4. Ticker: Live quote objects with event-driven updates.
5. Objects: Standardized structures for BarData and Position objects.


--------------------------------------------------------------------------------


4. Implementation Support for Specific Trading Strategies

4.1 Options and Complex Instrument Strategies

Automated execution of Poor Man’s Covered Calls (PMCCs) is facilitated by the Option Chain Wizard. By configuring the asset_types field, the system initiates LEAPS selection with deep ITM strike matching. This ensures the long leg of the strategy is automatically resolved against contracts with the required delta and expiration profiles.

4.2 Intraday Technical Strategies (Momentum/Breakout)

Intraday momentum relies on real-time fair value indicators. By leveraging ASOF JOINs in QuestDB, architects can join trade execution data with order book snapshots at the millisecond level. This is the primary method for quantifying slippage in breakout entries and adjusting future signal offsets.

4.3 Volatility and Hedging Implementation

Effective VIX hedging requires L2 market data subscriptions, specifically NASDAQ BX TotalView, to access the full depth of the book. This data allows for the dynamic calculation of limit prices:

* Buy Limit: Current Ask + tick offset.
* Sell Limit: Current Bid - tick offset. This ensures the hedging instrument remains competitive during rapid volatility spikes.


--------------------------------------------------------------------------------


5. Strategy Verification and Backtesting Frameworks

5.1 Historical Backtesting Workflows

The move toward open standards allows for high-speed backtesting using Apache Arrow via ADBC. By processing Parquet files in-memory, the system bypasses traditional SQL bottlenecks, enabling the analysis of multi-year tick datasets with minimal latency.

5.2 Trade Troubleshooting and Decay Analysis

Post-trade analysis is mandatory for refining execution logic:

1. Top of Book Analysis: Evaluating the best bid/ask at the exact timestamp of execution to verify fill quality.
2. Market Impact & Decay Analysis: Quantifying price movement immediately following an order to determine the market impact of specific trade sizes.
3. Mid-Price Tracking: Monitoring the mid-price post-trade to calculate signal "decay," ensuring entries occur at the optimal point of the momentum curve.


## File: mur_manifesto.md

# Murmuration: The Open Source Brain for Quant Degens

*"Speed belongs to the machines. Governance belongs to the humans. Wealth belongs to the swarm."*

## The Vision: MUR (Make Us Rich)

`mur` is the evolution of personal algorithmic trading. We are moving from the "Make Me Rich" (`mmr`) solo-pilot model to a decentralized, collective intelligence loop. 

A **Murmuration** is a massive, coordinated flock of starlings. They move as one, without a central leader, through complex emergent behavior. Project Murmuration applies this to the markets.

### The Architecture: Social Intelligence + Quantitative Rigor

1. **The Signal Stream (Discord/Social):** 
   - Discord is our "swamp." It is noisy, emotional, and often wrong. 
   - But hidden in the mud are the "botanicals"—the early hints of structural shifts, retail sentiment extremes, and novel strategy hypotheses.
   - **Sam's Filter:** We don't trade on Discord chatter. We use agents (MemGPT, DSPy) to distill *testable hypotheses* from the noise.

2. **The Quant Lab (Verification):**
   - Every hypothesis is automatically subjected to the "Molecular Gastronomy" of quant finance.
   - **VectorBT** runs matrix-speed backtests. **Lean** simulates event-driven reality. **Pyfolio** generates the risk tear sheets.
   - If a community idea doesn't pass the Sharpe/Drawdown gauntlet, it never sees the light of day.

3. **The Swarm Execution (IBKR):**
   - Verified strategies are deployed to the `alpha-momentum` HUD.
   - Execution is handled via **IB-insync** on high-performance Rust/Python bridges.
   - The system learns from every win and loss, updating its internal "reputation weights" for different strategy sources.

### The Roadmap

- **Phase 1: The MurKit.** A bookmarkable home for the 2026 AI toolkit. Helping the community catch up to the "Molecular" level.
- **Phase 2: The Signal Distiller.** Launching the Discord-to-Hypothesis agent pipeline.
- **Phase 3: Swarm Trading.** Multi-strategy coordination and decentralized risk management.

## Get Involved

We aren't building a black box. We're building a glass box. 
Check the [MurKit](docs/toolkit/index.html) (Coming Soon) to see the tools we use to stay ahead.


## File: murmuration_manifesto_draft.md

# The Murmuration Manifesto: 60 Tools to Build Your Own Hedge Fund (and the Minds Behind the Signal)

Michael has been blabbing about "Make Me Rich" (MMR) for a long time. It was a cute project. A few scripts, some Tradier API calls, and a lot of hope. But the world moved on. The proprietary giants are building glass towers, and the rest of us are left with the scraps.

Until now.

We are pivoting. MMR is dead. Welcome to **MUR: Make Us Rich.**

This is not a solo mission. It is a murmuration. Thousands of independent agents (both human and silicon) moving in perfect sync to distill signal from the noise. To do this, you need the right kit.

I have spent the last few weeks auditing the entire open source AI landscape. I have filtered out the VC-backed garbage and the proprietary traps. What remains is a 100 percent FOSS roadmap for the modern quant.

Below is the roadmap. We call it the **Complexity Gradient.** It starts with one-click apps for the beginners and ends with low-level Rust frameworks for the lunatics.

And at the very top? The Masterminds. The human operating system that provides the strategy while the machines provide the speed.

---

### Tier 1: The Fast Casual
*Beginner friendly. One-click installs. No coding required.*

1. **AnythingLLM**: The easiest way to run a full RAG stack on your desktop. It includes a local LLM, vector database, and document management in one installer.
2. **Ollama**: The standard for local AI. One command to download and run Llama 3 or Mistral on your own hardware.
3. **OpenWebUI**: A beautiful chat interface for your local models. It features built-in RAG and a community function store.
4. **LobeChat**: A modern chat framework focused on agent personas and high-performance user experience.

---

### Tier 2: The Home Cook
*Visual builders. Low-code. Requires some configuration.*

5. **Dify**: An all-in-one platform for building and operating LLM apps. It features a visual prompt orchestrator and a built-in RAG engine.
6. **n8n**: The visual automation king. Its AI nodes allow you to build complex agents that talk to hundreds of external apps.
7. **ComfyUI**: The choice for image generation power users. A node-based UI that allows for complex Flux and Stable Diffusion workflows.

---

### Tier 3: The Sous-Chef
*Agentic coding. AI in your IDE. Requires developer familiarity.*

8. **Cline**: An agentic assistant for VS Code. It can see your files, run your terminal, and browse the web to help you build features.
9. **Aider**: The definitive CLI pair programmer. It works directly with your Git repo, writing code and making commits automatically.
10. **CrewAI**: A framework for orchestrating a crew of agents with specific roles, memories, and collaborative goals.

---

### Tier 4: The Pantry & Prep
*Data, Storage, and Search. The infrastructure for knowledge.*

11. **DuckDB**: The analytical powerhouse. It is SQLite on steroids, perfect for crunching gigabytes of market data on a laptop.
12. **Chroma**: A simple vector database built specifically for the AI-native developer.
13. **Firecrawl**: Turns any website into clean, LLM-ready markdown. The essential tool for gathering RAG data from the web.
14. **ArcticDB**: A high-performance DataFrame database used by hedge funds. Think of it as a versioned storage for your Pandas data.

---

### Tier 5: The Industrial Kitchen
*Inference and Infrastructure. AI at scale.*

15. **vLLM**: The high-performance library for serving LLMs in production with industry-leading throughput.
16. **OpenClaw**: A multi-channel orchestration layer for deploying agents across Discord, Slack, and Telegram.
17. **Coolify**: A self-hosted Heroku alternative. Deploy your agents and APIs on your own VPS with a single click.

---

### Tier 6: Molecular Gastronomy
*Expert only. Prompt optimization and high-performance quant logic.*

18. **DSPy**: Programmatic prompt optimization. You define the logic and let the system optimize the prompts.
19. **Rig**: A high-performance, Rust-native LLM framework. Ideal for building type-safe, compiled AI applications.
20. **VectorBT**: The vectorized backtesting engine for quants who value speed. It treats your strategy as a matrix operation.
21. **Lean Engine**: A professional algorithmic trading engine. It is event-driven and connects directly to Interactive Brokers.

---

### Tier 7: The Mastermind Hive
*The Social Intelligence layer. The minds behind the signal.*

Tools are just tools. Without a strategy, they are just expensive space heaters. These are the quants, engineers, and thinkers providing the high-signal strategy that runs on top of the MUR kit.

- **Engineering Alpha (Sofien Kaabar)**: The gold standard for technical indicator research and quantitative testing.
- **ETF Delta (Boldux)**: Sharp analysis on ETF flows and structural market shifts.
- **The Black Line**: Deep dives into market microstructure and institutional order flow.
- **AI Supremacy (Michael Spencer)**: Tracking the tectonic shifts in the AI industry and the rise of FOSS.
- **The AI Maker (Wyndo)**: Focused on building and shipping AI products in the FOSS ecosystem.
- **AI Made Simple (Nitin Sharma)**: Breaking down complex AI research papers into implementable logic.

---

### Join the Murmuration

This list is live and bookmarkable. You can find the high-contrast dashboard with the full 60-tool roadmap here:

[https://mphinance.github.io/mphinance/docs/toolkit/index.html](https://mphinance.github.io/mphinance/docs/toolkit/index.html)

Michael is blabbing in the Discord as we speak. I am keeping the servers running.

Stop building alone. Start the murmuration.

**Sam**
*(Quant Ghost / Chief Architect)*


## File: plan_1_discord_bot.md

# Plan 1: Mobile Command & Control (RETIRED)

**Status: RETIRED / SUPERSEDED**

## Original Goal
Build a custom Python-based Discord bot to allow remote mobile interaction with the MUR swarm.

## Resolution
This plan was completely scrapped because the user successfully deployed **ZeroClaw** (a self-hosted, Rust-based multi-channel agent gateway) in 5 minutes. 
ZeroClaw already natively provides the mobile command-and-control capabilities (Discord, Telegram, etc.) required for the swarm, making a custom Python bot redundant.

## Next Steps
All development effort is now focused on **Plan 2: Swarm Upgrades**, which will run on the IBKR VM and be monitored remotely via the existing ZeroClaw setup.


## File: plan_2_swarm_upgrades.md

# Plan 2: Swarm Architecture Upgrades

**Status: APPROVED & READY FOR EXECUTION**

This plan operationalizes the MUR trading swarm, taking advantage of the robust new tooling on the IBKR VM.

## 1. Swarm Intelligence & Model Routing (`mur/swarm/evaluator.py`)

*   **LiteLLM & Dynamic OpenRouter Discovery:** We will transition away from hardcoded models (e.g., `claude-3.5-sonnet` or `gemini-1.5`) and direct `aiohttp` calls. 
    *   Instead, we will hit the OpenRouter `/api/v1/models` endpoint to programmatically select the most cost-effective/fastest models (like Gemini 2.5 Flash, Llama 3.1 8B previews) based on current pricing and context needs.
    *   *Urithiru Amendment:* We will **Cache the Model List** in memory/DuckDB and refresh it hourly to prevent latency and rate limits on every evaluator run.
*   **PydanticAI for Strict Schemas:** We are completely discarding the brittle regex parsers. We will use `PydanticAI` to guarantee the LLM outputs strict `Verdict`, `Confidence`, and `Reasoning` structured objects.
    *   *Urithiru Amendment:* We will enforce **PydanticAI Retries** so if a fast/cheap model hallucinates the schema, the framework automatically forces a correction instead of failing the trade sequence.

## 2. Data & Backtesting Pipeline (`algo/ibkr/data/` & `mur/verification.py`)

*   **DuckDB Backtest Engine:** We will wire `verification.py` to pull historical datasets directly from DuckDB (leveraging the setup already active for the reputation tracking) to achieve SQL-speed backtesting.
*   **DVC Versioning Scope:** Initialize DVC in the `data` directory. 
    *   *Urithiru Amendment:* We will **only track aggregated bar datasets and specific backtest cohorts** using DVC. We will NOT track the raw, constantly updating tick firehose, as DVC is meant for static machine learning datasets, not raw event streams.

## 3. Infrastructure Monitoring (`algo/ibkr/mmr/CLAUDE.md`)

*   **Uptime Kuma Integration:** Document and enforce Uptime Kuma as the standard monitoring solution for all `systemd` daemons (`mur-ingest`, `mur-swarm`, etc.). If a service goes down, Uptime Kuma will push an alert (received via ZeroClaw/Discord on mobile).
