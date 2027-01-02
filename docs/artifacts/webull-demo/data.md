# TraderMatrix x Webull: the broker is a seam

Demo run of show. Audience: Webull institutional strategic partnerships.
Six minutes proving the connection layer already works, ninety seconds of product, one ask:
sandbox credentials and scope. Total 7:30.

## The shape of the call

| Beat | Starts | Runs |
|---|---|---|
| Open | 0:00 | 0:45 |
| Road map | 0:45 | 0:25 |
| Connect | 1:10 | 1:40 |
| Linked view | 2:50 | 1:50 |
| Your seam | 4:40 | 1:20 |
| Product | 6:00 | 1:30 |

The seam is the ask. The product beat is scheduled after it and skipped only if time runs out.

## On screen

- /settings?tab=connections : linked connections, reconnect and disconnect, under the member's control
- /journal/positions : connect entry, account tabs, history import, unmatched fills
- /journal/wheel : Broker Transactions, fills landing in the member's records
- Header Trade button : order ticket and the review step
- /chart/SYMBOL : Apex levels and gamma flip; Funds, Greeks, IV, Options Desk, Call It and Alerts panels when opened

Show ConnectTrade only, on a real linked account, demo data off. Private /broker-sync stays closed.
Place is never pressed.

## The script

Open, 0:00
- SCREEN: Camera.
- SAY: A member places a trade, then retypes it into a journal that night. We built the connection that removes the retyping.

Road map, 0:45
- SCREEN: Three lines: Connect / Linked view / Your seam.
- SAY: How a member connects today, what they see, and where Webull's API drops in. Interrupt anywhere.

Connect, 1:10
- SAY: First, the member links once, from their portfolio.
- SCREEN: /journal/positions, "Connect your broker". Stop before the broker list.
- SAY: This starts sign-in through ConnectTrade and returns here.
- SCREEN: /settings?tab=connections.
- SAY: They can reconnect or disconnect here. One link, under their control.

Linked view, 2:50
- SAY: Next, that link does the record keeping.
- SCREEN: Account tab; /journal/wheel Broker Transactions; unmatched fills if any.
- SAY: Positions, fills and history import. When we can't match a fill, the member decides: add it or ignore it.
- SAY: So: less typing, and uncertain fills are visible.

Your seam, 4:40
- SAY: The member reviews before anything is sent.
- SCREEN: Trade, ticket, Review order. Do not place; stay here.
- SAY: Here is your seam: connect, read, and order. We've built the direct Webull piece, with preview and place as separate steps. It needs your credentials. Send sandbox credentials and scope, and we'll show it running.

Product, 6:00 to 7:30
- SCREEN: /chart/SYMBOL.
- TELL: This is where a member already works, even before connecting a broker.
- SHOW: Gamma flip and Apex levels, on the price.
- SCREEN: Open Funds (ETF holders).
- SHOW: A plain gamma chart shows dealer positioning. This adds which ETFs we track hold the stock, and when they added or trimmed.
- TELL: So Webull joins a workspace, not another tab.

## The seam

| What the platform does | ConnectTrade today | Direct Webull |
|---|---|---|
| Connect | ConnectTrade sign-in | Webull sign-in, then member confirms |
| Positions | Account reads | Position reads |
| Fills | Sync, history import | Order history, same records |
| Unmatched | Add or ignore | Flagged, not guessed |
| Order | Review, then place | Preview with cost and fee, then place |

Unverified: whether direct Webull's unmatched fills reach the same list.

## Recorded cut, 3:00

| Time | Shot | Say |
|---|---|---|
| 0:00 | Title | Stop retyping trades. |
| 0:15 | Connect button | The member links once, through ConnectTrade. |
| 0:40 | Connections | They control the link. |
| 1:00 | Account tab, fills | Positions and fills feed their records. |
| 1:35 | Review order | They review before sending. |
| 1:50 | Connect button, account tab | Our direct Webull piece slots in here, awaiting your credentials. |
| 2:15 | Review order | Connect, read, order: that's your seam. |
| 2:40 | Chart | Levels where members already work. |
| 2:50 | Funds panel | Plus which tracked ETFs hold it. |

## Do not say

- ConnectTrade is a stopgap or being replaced.
- Webull is live or tested.
- Any member count or revenue.
- Compliance promises, dates, or another broker's name.
- "Your data never leaves us."
- The funds data is proprietary, real-time, hedge funds, or every holder. It is daily holdings files from the ETFs we track. No competitor comparisons.

## Likely questions

- Is this ConnectTrade? Yes. Our direct Webull build plugs into the same places.
- Why direct, then? The member signs in with you, with no aggregator between.
- How are Webull tokens stored? Encrypted; blanked on disconnect.
- Can your AI place Webull orders? No.
- Where does the funds data come from? Daily holdings files from the ETFs we track. Not 13F filings.

## Prep

1. Premium or admin login, trading enabled, tabs preloaded, and one symbol that carries both gamma levels and ETF holders.
2. Hide broker names, account numbers and balances, especially when recording.
3. Rehearse once against the clock. Never press Place.
4. Redirect verified in Railway production: WEBULL_REDIRECT_URI is https://api.tradermatrix.pro/api/webull/callback, so nothing rides on the code fallback. The old api.traderdaddy.pro default is being removed; that hostname retires today.
5. Asked for a live Webull account: "That's the next call, once we have your credentials."

Built from the TraderMatrix code and the Webull thread of 31 Dec 2026 to 1 Jan 2027.
