# SovereignFX Stress Lab

A zero-dependency Python CLI for multi-currency treasury stress testing, hedge-ratio gating, and CFO exception memos.

> **Data Notice:** Bundled CSVs (`positions.csv`, `shocks.csv`) and committed `outputs/` artifacts use **synthetic/anonymized** demonstration data only. No client, bank, or confidential tender data is included.

## Workflow Flowchart

```mermaid
flowchart LR
    A["positions.csv<br/>Exposures & Hedge Ratios"] --> C["sovereignfx.py<br/>Stress & Gate Engine"]
    B["shocks.csv<br/>FX Shock Scenarios"] --> C
    C --> D["outputs/stress_report.csv<br/>Line-by-Line Audit Table"]
    C --> E["outputs/cfo_memo.md<br/>Escalation Memo"]
    C --> F{"Policy Gate"}
    F -->|"Within limit"| G["APPROVE"]
    F -->|"Mid-band shock"| H["HEDGE_MORE"]
    F -->|"Severe breach"| I["FREEZE"]
```

## Quick Start
```bash
python sovereignfx.py positions.csv shocks.csv outputs
```

## User Guide
1. **Clone or download** the repo and confirm Python 3.10+ is installed (no external packages needed).
2. **Edit `positions.csv`** with headers: `entity,currency,base_currency,net_exposure_ccy,spot_rate,hedge_ratio,policy_max_loss_pct`.
3. **Edit `shocks.csv`** with headers: `scenario,ccy,shock_pct` (example: `-12.0` for a -12% move).
4. **Run the CLI** to generate `outputs/stress_report.csv` and `outputs/cfo_memo.md`.
5. **Review gates:** `FREEZE` (escalate/hold), `HEDGE_MORE` (re-price hedge), `APPROVE` (within policy).

## Sample Output
![SovereignFX Stress Lab Output](demo.png)
