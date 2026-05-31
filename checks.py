"""Data-quality checks. Returns a machine-readable report and prints a summary."""
from __future__ import annotations
import pandas as pd


def run(raw: pd.DataFrame, clean: pd.DataFrame) -> dict:
    rep = {
        "rows_in": int(len(raw)),
        "rows_out": int(len(clean)),
        "rows_dropped": int(len(raw) - len(clean)),
        "columns": list(clean.columns),
        "null_rate": {c: round(float(clean[c].isna().mean()), 4) for c in clean.columns},
        "duplicate_ids": int(clean["id"].duplicated().sum()) if "id" in clean.columns else 0,
    }
    if "amount" in clean.columns:
        s = clean["amount"].dropna()
        rep["amount_stats"] = {
            "count": int(s.count()),
            "min": float(s.min()) if len(s) else None,
            "max": float(s.max()) if len(s) else None,
            "mean": round(float(s.mean()), 2) if len(s) else None,
        }
    rep["status"] = "ok" if rep["duplicate_ids"] == 0 else "warn"
    return rep


def print_summary(rep: dict) -> None:
    print("\n--- data quality ---")
    print(f"  in/out/dropped : {rep['rows_in']} / {rep['rows_out']} / {rep['rows_dropped']}")
    print(f"  duplicate ids  : {rep['duplicate_ids']}")
    worst = sorted(rep["null_rate"].items(), key=lambda x: -x[1])[:3]
    print("  highest null%  : " + ", ".join(f"{k}={v:.0%}" for k, v in worst))
    print(f"  status         : {rep['status'].upper()}")
