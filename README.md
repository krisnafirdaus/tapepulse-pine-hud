# TapePulse · Free CME Futures Session Levels & 5-Year Probability HUD (Pine Script v6)

Open-source (**MPL-2.0**) TradingView **Pine Script v6** indicator for **CME Globex futures** (`ES`/`MES`, `NQ`/`MNQ`, `GC`/`MGC`, `CL`/`MCL`) built by **[TapePulse](https://www.tapepulse.app)**.

Computes all session levels strictly causally from your own TradingView chart bars (zero external raw exchange feeds), overlays derived **5-year CME Globex hit rates** (`1,277 NY RTH` and `1,281 ASIA` sessions, Jan 2022–Dec 2026, roll days excluded), and optionally emits non-repainting closed-bar **AI Agent JSON alert packets (`tapepulse-hud/v1`)** plus **Data Window exports**.

## Included Levels, Telemetry & HUD Metrics
- **ORB15** (`09:30–09:45 ET`) High / Low + 1x Extension & Both-Sides Sweep odds
- **IB60** (`09:30–10:30 ET`) High / Low + 1-Side vs. 2-Side Break odds
- **8–9 AM ET Pre-Market Range** + Midpoint + `<1.0x MAE` survival rates
- **90m Pre-RTH Range (`08:00–09:30 ET`)** + Midpoint
- **Prior NY RTH High / Low / Yesterday's Close (`PDH / PDL / PDC`)** — strictly causal from chart bars, with active level prices, `(Forming)` / `(Prev)` / `Waiting` status tags, and causal ASIA ORB15 / IB60 / VWAP levels right inside the HUD table
- **Session VWAP + 2σ Bands** with Inside-IB vs. Post-IB reversion odds
- **Data Window Telemetry:** `ORB15 State`, `IB60 State`, `VWAP Z-Score`, `Relative Volume (20)`, `ATR (14)`, and `ADR (20D)`
- **Closed-Bar JSON Packets (`tapepulse-hud/v1`):** non-repainting (`barstate.isconfirmed`) alerts for session events or every bar close
- Auto-detects micro & mini symbols (`MES → ES`, `MNQ → NQ`, `MGC → GC`, `MCL → CL`)

## Repository Contents
- [`tapepulse_session_playbook_hud.pine`](./tapepulse_session_playbook_hud.pine) — Open-source Pine Script v6 indicator
- [`PACKET_SCHEMA.md`](./PACKET_SCHEMA.md) — Full `tapepulse-hud/v1` JSON schema, ADR width buckets, and sample payload
- [`AGENT_PROMPT.md`](./AGENT_PROMPT.md) — Ready-to-paste AI analyst prompt pairing HUD packets with TapePulse Remote MCP
- [`webhook_receiver.py`](./webhook_receiver.py) — Minimal zero-dependency local Python webhook receiver
- [`LICENSE`](./LICENSE) — Mozilla Public License 2.0 (MPL-2.0)

## Quick Install in TradingView
1. Open [`tapepulse_session_playbook_hud.pine`](./tapepulse_session_playbook_hud.pine) and copy the entire script.
2. In TradingView, open **Pine Editor** → **Create new** → **Indicator**, paste the script, and click **Add to chart** (enable **Extended Trading Hours (ETH)** on `1m`/`3m`/`5m`/`15m` charts so pre-RTH ranges populate).
3. Switch between **NY RTH** and **ASIA** probability tables in the indicator settings.

---

## TradingView Script Description (Copy-Paste — 100% House-Rules Safe)

```markdown
### Overview
**TapePulse — CME Futures Session Levels & 5Y Playbook HUD** plots key intraday New York session structure levels strictly from your own TradingView chart bars, displays a compact 5-year historical probability reference table for **ES, NQ, GC, and CL** (including Micro contracts **MES, MNQ, MGC, and MCL**), and optionally emits non-repainting structured JSON session packets on closed bars for AI assistants and automation workflows.

No external price feeds, no repainting, no lookahead, and zero invite-only lock-in — 100% open-source Pine Script v6.

---

### What It Plots (All Calculated Strictly Causally From Chart Bars)
- **ORB15 (09:30–09:45 ET):** First 15-minute NY Opening Range High & Low.
- **IB60 (09:30–10:30 ET):** First 60-minute NY Initial Balance High & Low.
- **8–9 AM ET Range + Midpoint:** Pre-open NY range high, low, and 50% midpoint.
- **90m Pre-RTH Range (08:00–09:30 ET) + Midpoint:** Extended pre-open range high, low, and midpoint.
- **PDH / PDL / PDC:** Previous New York RTH session High, Low, and Yesterday's Close (`PDC`) — plotted directly on chart and listed with exact chart-bar numbers inside the HUD table.
- **Session VWAP + ±2σ Bands:** Anchored to the 09:30 ET NY RTH open.
- **Data Window Telemetry:** Machine-readable `ORB15 State`, `IB60 State`, `VWAP Z-Score`, `Relative Volume (20)`, `ATR (14)`, and `ADR (20D)` values in TradingView's Data Window.

---

### 5-Year Empirical CME Probability Table (HUD)
The optional corner table automatically detects the active futures root (`ES`/`MES`, `NQ`/`MNQ`, `GC`/`MGC`, `CL`/`MCL`, or manual override), shows live causal session state (`ORB`, `IB`, `VWAP z-score`) plus exact local chart-bar level prices (`Yesterday Close / PDC`, `PDH / PDL`, `ORB15`, `IB60`, `8–9 AM Mid / VWAP`), and lets you toggle between **NY RTH** and **ASIA** session focus.

**Dataset & Methodology:**
- **Sample:** 1,277 NY RTH sessions & 1,281 ASIA sessions (`00:00–07:00 UTC`) across CME Globex 1-minute data (`Jan 2022 – Dec 2026`).
- **Clean Filtering:** Quarterly/monthly contract roll days are excluded from all ratios.
- **Key Metrics Shown (NY RTH):**
  - *Small Gap Fill (<0.25 ADR)* — intraday fill rate when the NY open gaps modestly.
  - *IB60 1-Side / 2-Side Break* — how often price extends one side cleanly vs. sweeping both sides.
  - *ORB15 1.0x Extension (Normal vs. Wide)* — compares normal opening ranges against already-extended wide ranges.
  - *ORB15 Both-Sides Sweep* — frequency of two-sided opening range chop.
  - *VWAP 2σ Mean Reversion (Inside IB vs. Post-IB Break)* — highlights the sharp drop in fade success once the first-hour IB breaks.
  - *8–9 AM & 90m Pre-RTH Midpoint Touch (<1x MAE)* — shows raw midpoint touch rate alongside survival rate *before* 1.0x adverse excursion (MAE).
- **Key Metrics Shown (ASIA):**
  - Highlights how often Asia ORB15 and IB60 breakouts sweep both sides (`1.9x–3.2x` higher IB60 double-break rates on NQ & GC vs. NY) alongside inside-IB VWAP reversion rates.

---

### Optional AI Agent JSON Alerts (Closed Bars Only)
Want an LLM assistant, webhook receiver, or automation workflow to read your chart structure without screenshots?
1. In indicator **Settings → AI Agent JSON Packet**, pick **Session events only** (fires on `ORB15`, `IB60`, `VWAP ±2σ`, `8–9 AM`, or `90m` breaks/sweeps) or **Every bar close**.
2. Create one TradingView alert with **Condition:** `TapePulse · CME Session Levels & 5Y Playbook HUD` → **`Any alert() function call`**, tick **Webhook URL**, and leave the message box blank.
3. Every closed bar emits a compact `tapepulse-hud/v1` JSON packet containing closed candle anatomy, recent candles, session levels, canonical ADR width buckets, causal break/sweep states, and the 5-year reference stats.

---

### How to Use It
1. Apply on an intraday chart (`1m`, `3m`, `5m`, or `15m`) of `ES1!`, `MES1!`, `NQ1!`, `MNQ1!`, `GC1!`, `MGC1!`, `CL1!`, or `MCL1!` with **Extended Trading Hours (ETH)** enabled so pre-RTH ranges (`08:00–09:30 ET`) populate accurately.
2. Toggle individual level lines on/off in Settings to keep your chart clean.
3. Switch **HUD Session Focus** between `NY RTH` and `ASIA` depending on which session you are trading.

*Disclaimer: This open-source script is strictly for informational and educational research. Historical probabilities do not guarantee future performance. Futures trading involves substantial risk of loss.*
```

---

## AI Agent Bridge (TradingView HUD → TapePulse Remote MCP)

> Keep this section in GitHub / TapePulse docs only (do **not** paste external URLs into the TradingView Community Script description above).

Pair your TradingView chart packets with **TapePulse Remote MCP (`https://www.tapepulse.app/mcp`)** so your AI agent gets both **local chart structure** and **derived CME order flow, dealer gamma (GEX), macro blackouts, and 4,000-replay Time Machine odds** — with zero CME market-data redistribution:

1. **Start the local zero-dependency receiver** ([`webhook_receiver.py`](./webhook_receiver.py)):
   ```bash
   python3 webhook_receiver.py --port 8787 --token CHANGE_ME
   cloudflared tunnel --url http://127.0.0.1:8787
   ```
   Paste `https://<your-tunnel>/webhook?token=CHANGE_ME` into your TradingView alert (`Any alert() function call`).
2. **Connect TapePulse Remote MCP** in Claude Code, Claude Desktop, Cursor, or n8n (see https://www.tapepulse.app/agents).
3. **Load the analyst prompt** from [`AGENT_PROMPT.md`](./AGENT_PROMPT.md) and ask your agent to evaluate `packets/latest.json`.
4. **Full field reference & sample payload:** [`PACKET_SCHEMA.md`](./PACKET_SCHEMA.md).

## Full Workbench, Live Playbooks & Remote MCP
- **Main Workbench:** https://www.tapepulse.app
- **Free Daily Session Brief & Blackout Countdown:** https://www.tapepulse.app/today
- **5-Year CME Futures Playbooks & Free Micro Sizing Calculators (`ES`, `NQ`, `GC`, `CL`, `HG`):** https://www.tapepulse.app/futures
- **Out-of-Sample Strategy Audits:** https://www.tapepulse.app/research
- **Remote CME MCP Server for Claude / Cursor / Codex:** https://www.tapepulse.app/agents
- **Updates on X:** https://x.com/tapepulseapp

## License & Trademarks
- **License:** [Mozilla Public License 2.0 (MPL-2.0)](./LICENSE) — Copyright © 2026 TapePulse (BALIRICA INC). Aligns with TradingView's default open-source script license: anyone may inspect, use, and build on this script, and modifications to covered files must remain open under MPL-2.0.
- **Trademarks:** CME, CME Globex, E-mini, Micro E-mini, TradingView, and Pine Script are trademarks or registered trademarks of their respective owners. TapePulse is an independent analytics project and is not affiliated with, sponsored by, or endorsed by CME Group or TradingView.

---

*Informational & educational tools only. Not financial advice. Futures trading involves substantial risk of loss.*
