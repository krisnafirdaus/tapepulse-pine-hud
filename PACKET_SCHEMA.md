# Packet Schema: `tapepulse-hud/v1`

Emitted by `pine/tapepulse_session_playbook_hud.pine` strictly on closed TradingView bars (`barstate.isconfirmed` + `alert.freq_once_per_bar_close`).

All price levels and candle fields are computed **locally from the user's own TradingView chart bars** and delivered directly from TradingView to the user's own webhook endpoint. Missing values are serialized as JSON `null`, and every numeric ratio uses leading-zero JSON formatting (`0.##`).

---

## Top-Level Fields

| Field | Type | Description |
|---|---|---|
| `schema` | string | Always `"tapepulse-hud/v1"` |
| `event` | enum | `IB60_BOTH_SIDES`, `IB60_BREAK_HIGH`, `IB60_BREAK_LOW`, `ORB15_BOTH_SIDES`, `ORB15_BREAK_HIGH`, `ORB15_BREAK_LOW`, `VWAP_2SIGMA_HIGH`, `VWAP_2SIGMA_LOW`, `R89_SWEEP_HIGH`, `R89_SWEEP_LOW`, `R90_SWEEP_HIGH`, `R90_SWEEP_LOW`, `BAR_CLOSE` |
| `market` | enum | Canonical CME root (`ES`, `NQ`, `GC`, `CL`; micros `MES`/`MNQ`/`MGC`/`MCL` auto-map to root) |
| `symbol` | string | Exchange prefix and chart ticker, e.g. `CME_MINI:ES1!` |
| `timeframe` | string | TradingView timeframe code (`1`, `3`, `5`, `15`, etc.) |
| `session` | enum | `NY` (`09:30–16:00 ET`), `ASIA` (`00:00–07:00 UTC`), or `ETH` |
| `time` | string | Bar close timestamp in ISO-8601 UTC |
| `state_code` | string | Compact one-line summary: `TP\|<MKT>\|<SESS>\|<TF>\|ORB:<STATE>\|IB:<STATE>\|VWAP:<Z>s\|R89:<STATE>` |
| `candle` | object | Current closed bar anatomy (`open`, `high`, `low`, `close`, `volume`, `direction`, `body_pct`, `upper_wick_pct`, `lower_wick_pct`, `close_pos_pct`, `range_atr`) |
| `recent_candles` | array | Last `N` closed bars (default 5, oldest first; `bars_ago: 0` is current bar) |
| `volatility` | object | `atr14`, `adr20` (20-day prior completed daily average range, zero lookahead), `rel_vol` (volume / 20-bar SMA) |
| `levels` | object | `orb15_high`, `orb15_low`, `ib60_high`, `ib60_low`, `r89_high`, `r89_low`, `r89_mid`, `r90_high`, `r90_low`, `r90_mid`, `pdh`, `pdl`, `pdc`, `vwap`, `vwap_up2`, `vwap_dn2` |
| `session_state` | object | Causal break/sweep states and ADR width buckets (details below) |
| `playbook_5y` | object | Synced 5-year CME Globex reference hit rates for `market` (NY RTH & ASIA) |

---

## `session_state` & Canonical ADR Buckets

Width buckets match TapePulse's 5-year CME probability engine (`engine/stats/probabilities/calc.py`):

| Field | Values | ADR Ratio Rule |
|---|---|---|
| `gap_dir` | `UP`, `DOWN`, `FLAT`, `NA` | NY open vs prior NY RTH close |
| `gap_bucket` | `SMALL`, `MEDIUM`, `LARGE`, `NA` | `< 0.25` SMALL · `< 0.60` MEDIUM · `>= 0.60` LARGE |
| `gap_filled` | boolean | True once NY RTH bar trades through prior NY close |
| `orb15` | `IDLE`, `FORMING`, `INSIDE`, `BREAK_HIGH`, `BREAK_LOW`, `BOTH_SIDES` | Causal post-09:45 ET closed-bar latch |
| `orb15_width_bucket` | `TIGHT`, `NORMAL`, `WIDE`, `NA` | `< 0.30` TIGHT · `< 0.55` NORMAL · `>= 0.55` WIDE |
| `ib60` | `IDLE`, `FORMING`, `INSIDE`, `BREAK_HIGH`, `BREAK_LOW`, `BOTH_SIDES` | Causal post-10:30 ET closed-bar latch |
| `ib60_width_bucket` | `TIGHT`, `NORMAL`, `WIDE`, `NA` | `< 0.50` TIGHT · `< 0.85` NORMAL · `>= 0.85` WIDE |
| `r89` | `IDLE`, `FORMING`, `INSIDE`, `SWEEP_HIGH`, `SWEEP_LOW`, `BOTH_SIDES` | 08:00–09:00 ET pre-market range sweep |
| `r89_width_bucket` | `TIGHT`, `NORMAL`, `WIDE`, `NA` | `< 0.20` TIGHT · `< 0.35` NORMAL · `>= 0.35` WIDE |
| `r89_mid_touched` | boolean | True if midpoint touched after sweep |
| `r90` | `IDLE`, `FORMING`, `INSIDE`, `SWEEP_HIGH`, `SWEEP_LOW`, `BOTH_SIDES` | 08:00–09:30 ET pre-RTH range sweep |
| `r90_width_bucket` | `TIGHT`, `NORMAL`, `WIDE`, `NA` | `< 0.25` TIGHT · `< 0.45` NORMAL · `>= 0.45` WIDE |
| `r90_mid_touched` | boolean | True if midpoint touched after sweep |
| `vwap_stretch` | `ABOVE_2SIGMA`, `BELOW_2SIGMA`, `INSIDE`, `NA` | Based on `vwap_z = (close - vwap) / stdev` |
| `vwap_z` | number or null | Distance from NY session VWAP in standard deviations |

---

## Example Packet (Illustrative)

```json
{
  "schema": "tapepulse-hud/v1",
  "event": "IB60_BREAK_HIGH",
  "market": "ES",
  "symbol": "CME_MINI:ES1!",
  "timeframe": "5",
  "session": "NY",
  "time": "2026-12-04T15:40:00Z",
  "state_code": "TP|ES|NY|5|ORB:BREAK_HIGH|IB:BREAK_HIGH|VWAP:+1.6s|R89:SWEEP_HIGH",
  "candle": {
    "open": 6042.50,
    "high": 6048.25,
    "low": 6041.75,
    "close": 6047.50,
    "volume": 28410,
    "direction": "bull",
    "body_pct": 76.9,
    "upper_wick_pct": 11.5,
    "lower_wick_pct": 11.5,
    "close_pos_pct": 88.5,
    "range_atr": 1.38
  },
  "recent_candles": [
    {"bars_ago": 4, "o": 6034.25, "h": 6037.00, "l": 6033.50, "c": 6036.50, "v": 15210, "dir": "bull", "body_pct": 64.3, "close_pos_pct": 85.7, "range_atr": 0.74},
    {"bars_ago": 3, "o": 6036.50, "h": 6039.25, "l": 6035.75, "c": 6038.75, "v": 16890, "dir": "bull", "body_pct": 64.3, "close_pos_pct": 85.7, "range_atr": 0.74},
    {"bars_ago": 2, "o": 6038.75, "h": 6041.50, "l": 6038.00, "c": 6040.75, "v": 18440, "dir": "bull", "body_pct": 57.1, "close_pos_pct": 78.6, "range_atr": 0.74},
    {"bars_ago": 1, "o": 6040.75, "h": 6043.00, "l": 6040.00, "c": 6042.50, "v": 19120, "dir": "bull", "body_pct": 58.3, "close_pos_pct": 83.3, "range_atr": 0.64},
    {"bars_ago": 0, "o": 6042.50, "h": 6048.25, "l": 6041.75, "c": 6047.50, "v": 28410, "dir": "bull", "body_pct": 76.9, "close_pos_pct": 88.5, "range_atr": 1.38}
  ],
  "volatility": {
    "atr14": 4.71,
    "adr20": 54.25,
    "rel_vol": 1.62
  },
  "levels": {
    "orb15_high": 6036.25,
    "orb15_low": 6021.50,
    "ib60_high": 6044.00,
    "ib60_low": 6019.75,
    "r89_high": 6031.50,
    "r89_low": 6018.25,
    "r89_mid": 6024.88,
    "r90_high": 6032.75,
    "r90_low": 6018.25,
    "r90_mid": 6025.50,
    "pdh": 6049.50,
    "pdl": 5998.00,
    "pdc": 6024.75,
    "vwap": 6035.25,
    "vwap_up2": 6050.50,
    "vwap_dn2": 6020.00
  },
  "session_state": {
    "gap_dir": "UP",
    "gap_bucket": "SMALL",
    "gap_filled": true,
    "orb15": "BREAK_HIGH",
    "orb15_width_adr": 0.27,
    "orb15_width_bucket": "TIGHT",
    "ib60": "BREAK_HIGH",
    "ib60_width_adr": 0.45,
    "ib60_width_bucket": "TIGHT",
    "r89": "SWEEP_HIGH",
    "r89_width_bucket": "NORMAL",
    "r89_mid_touched": false,
    "r90": "SWEEP_HIGH",
    "r90_width_bucket": "NORMAL",
    "r90_mid_touched": false,
    "vwap_stretch": "INSIDE",
    "vwap_z": 1.61
  },
  "playbook_5y": {
    "ny_small_gap_fill": "84.2% (n=531)",
    "ny_ib60_1side_2side": "69.8% / 27.9%",
    "ny_orb15_1x_norm_wide": "48.1% / 32.7%",
    "ny_orb15_both_sides": "60.5%",
    "ny_vwap_2s_in_post_ib": "90.4% / 60.4%",
    "ny_r89_mid_lt1x_mae": "74.7% (64.2%)",
    "ny_r90_mid_lt1x_mae": "75.6% (63.7%)",
    "asia_orb15_both_sides": "62.7% (797/1271)",
    "asia_ib60_both_sides": "37.2% (1.3x NY)",
    "asia_vwap_2s_in_ib": "91.7% (n=2784)"
  }
}
```
