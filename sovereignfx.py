import csv
import sys
from pathlib import Path


def load_csv(path: Path):
    with path.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def run_stress(positions_path: Path, shocks_path: Path, out_dir: Path):
    positions = load_csv(positions_path)
    shocks = load_csv(shocks_path)

    shock_map = {}
    for row in shocks:
        key = (row["scenario"].strip(), row["ccy"].strip().upper())
        shock_map[key] = float(row["shock_pct"]) / 100.0

    scenarios = sorted({r["scenario"].strip() for r in shocks})
    report_rows = []

    for pos in positions:
        entity = pos["entity"].strip()
        ccy = pos["currency"].strip().upper()
        base_ccy = pos["base_currency"].strip().upper()
        exposure = float(pos["net_exposure_ccy"])
        spot = float(pos["spot_rate"])
        hedge_ratio = float(pos["hedge_ratio"])
        max_loss_pct = float(pos["policy_max_loss_pct"])

        unhedged_base = exposure * spot
        unhedged_share = max(0.0, 1.0 - hedge_ratio)

        for scen in scenarios:
            shock = shock_map.get((scen, ccy), 0.0)
            stressed_spot = spot * (1.0 + shock)
            pnl_base = exposure * (stressed_spot - spot) * unhedged_share
            loss_pct_of_book = (pnl_base / unhedged_base) * 100.0 if unhedged_base else 0.0

            if loss_pct_of_book < -max_loss_pct * 1.5:
                gate = "FREEZE"
            elif loss_pct_of_book < -max_loss_pct:
                gate = "HEDGE_MORE"
            else:
                gate = "APPROVE"

            report_rows.append({
                "scenario": scen,
                "entity": entity,
                "ccy": ccy,
                "base_ccy": base_ccy,
                "hedge_ratio": f"{hedge_ratio:.2f}",
                "shock_pct": f"{shock * 100:.1f}",
                "pnl_base": f"{pnl_base:.2f}",
                "loss_pct_of_book": f"{loss_pct_of_book:.2f}",
                "gate": gate,
            })

    out_dir.mkdir(parents=True, exist_ok=True)
    csv_out = out_dir / "stress_report.csv"
    with csv_out.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(report_rows[0].keys()))
        writer.writeheader()
        writer.writerows(report_rows)

    freezes = [r for r in report_rows if r["gate"] == "FREEZE"]
    hedges = [r for r in report_rows if r["gate"] == "HEDGE_MORE"]

    memo_lines = [
        "# SovereignFX Treasury Stress Memo (Synthetic Data)",
        "",
        f"- **Total scenario-position rows evaluated:** {len(report_rows)}",
        f"- **FREEZE gates triggered:** {len(freezes)}",
        f"- **HEDGE_MORE gates triggered:** {len(hedges)}",
        "",
        "## Action Items",
    ]
    for r in freezes + hedges:
        memo_lines.append(
            f"- **[{r['gate']}]** {r['entity']} ({r['ccy']}/{r['base_ccy']}) in `{r['scenario']}`: "
            f"P&L impact `{r['pnl_base']}` (`{r['loss_pct_of_book']}%` vs hedge `{r['hedge_ratio']}`)"
        )

    memo_out = out_dir / "cfo_memo.md"
    memo_out.write_text("\n".join(memo_lines), encoding="utf-8")

    print(f"Wrote {csv_out} and {memo_out} ({len(freezes)} FREEZE, {len(hedges)} HEDGE_MORE)")


if __name__ == "__main__":
    pos_file = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("positions.csv")
    shock_file = Path(sys.argv[2]) if len(sys.argv) > 2 else Path("shocks.csv")
    out_folder = Path(sys.argv[3]) if len(sys.argv) > 3 else Path("outputs")
    run_stress(pos_file, shock_file, out_folder)