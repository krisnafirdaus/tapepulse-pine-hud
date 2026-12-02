# TapePulse · Free CME Futures Session Levels & 5-Year Probability HUD (Pine Script v6)

Open-source (**MPL-2.0**) TradingView **Pine Script v6** indicator for **CME Globex futures** (`ES`/`MES`, `NQ`/`MNQ`, `GC`/`MGC`, `CL`/`MCL`) built by **[TapePulse](https://www.tapepulse.app)**.

Computes all session levels strictly causally from your own TradingView chart bars (zero external raw exchange feeds) and overlays derived **5-year CME Globex hit rates** (`1,267 NY RTH` and `1,271 ASIA` sessions, Jan 2022–Nov 2026, roll days excluded).

## Included Levels & HUD Metrics
- **ORB15** (`09:30–09:45 ET`) High / Low + 1x Extension & Both-Sides Sweep odds
- **IB60** (`09:30–10:30 ET`) High / Low + 1-Side vs. 2-Side Break odds
- **8–9 AM ET Pre-Market Range** + Midpoint + `<1.0x MAE` survival rates
- **90m Pre-RTH Range (`08:00–09:30 ET`)** + Midpoint
- **Prior NY RTH High / Low (`PDH / PDL`)**
- **Session VWAP + 2σ Bands** with Inside-IB vs. Post-IB reversion odds
- Auto-detects micro & mini symbols (`MES → ES`, `MNQ → NQ`, `MGC → GC`, `MCL → CL`)

## Quick Install in TradingView
1. Open [`tapepulse_session_playbook_hud.pine`](./tapepulse_session_playbook_hud.pine) and copy the entire script.
2. In TradingView, open **Pine Editor** → **Create new** → **Indicator**, paste the script, and click **Add to chart**.
3. Switch between **NY RTH** and **ASIA** probability tables in the indicator settings.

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
