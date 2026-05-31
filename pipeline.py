#!/usr/bin/env python3
"""mini-etl — a tiny, readable ELT pipeline.

Ingest raw CSV/JSON -> clean & transform -> load to Parquet/CSV -> data-quality report.

Usage:
    python pipeline.py --in data/sample_raw.csv --out out/clean.parquet --report out/dq_report.json
"""
from __future__ import annotations
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

import transforms
import checks


def extract(path: str) -> pd.DataFrame:
    p = Path(path)
    ext = p.suffix.lower()
    if ext in (".csv", ".tsv"):
        return pd.read_csv(p, dtype=str, keep_default_na=False,
                           sep="\t" if ext == ".tsv" else ",")
    if ext in (".json", ".jsonl"):
        return pd.read_json(p, lines=ext == ".jsonl", dtype=str)
    sys.exit(f"unsupported input format: {ext}")


def load(df: pd.DataFrame, path: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    ext = p.suffix.lower()
    if ext == ".parquet":
        df.to_parquet(p, index=False)
    elif ext == ".csv":
        df.to_csv(p, index=False, encoding="utf-8-sig")
    else:
        sys.exit(f"unsupported output format: {ext}")


def main() -> None:
    ap = argparse.ArgumentParser(description="mini-etl pipeline")
    ap.add_argument("--in", dest="src", required=True, help="raw input (csv/tsv/json/jsonl)")
    ap.add_argument("--out", dest="dst", default="out/clean.parquet", help="cleaned output (parquet/csv)")
    ap.add_argument("--report", dest="report", default="out/dq_report.json", help="data-quality report (json)")
    a = ap.parse_args()

    raw = extract(a.src)
    print(f"extracted {len(raw)} rows")

    clean = transforms.run(raw)
    print(f"transformed -> {len(clean)} rows")

    report = checks.run(raw, clean)
    load(clean, a.dst)
    Path(a.report).parent.mkdir(parents=True, exist_ok=True)
    Path(a.report).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"loaded -> {a.dst}")
    checks.print_summary(report)


if __name__ == "__main__":
    main()
