# mini-etl

A tiny, readable **ELT pipeline** you can actually follow end to end. It ingests messy raw data (CSV/JSON), cleans and transforms it through a declarative step list, loads the result to Parquet/CSV, and emits a **data-quality report** so you can trust the output.

Built as a compact reference for how I structure data pipelines: small, testable steps; explicit quality gates; no framework magic.

```
  raw.csv ─▶ extract ─▶ transform (trim → normalize → parse → dedupe → derive) ─▶ load ─▶ clean.parquet
                                          │
                                          └─▶ data-quality checks ─▶ dq_report.json
```

## What it demonstrates

- **Declarative transforms** — the pipeline is just a list of pure `DataFrame -> DataFrame` functions (`transforms.PIPELINE`), so steps are easy to read, reorder, and test.
- **Real cleaning** — whitespace trimming, email normalization, currency/number parsing (`"12,000円" -> 12000`), date parsing with graceful failure, de-duplication on a key, and a derived bucket column.
- **Quality gates** — every run produces null-rate per column, dropped-row counts, duplicate detection, and basic stats, with an overall `ok` / `warn` status.
- **Format flexibility** — CSV/TSV/JSON in, Parquet/CSV out.

## Quickstart

```bash
pip install -r requirements.txt
python pipeline.py --in data/sample_raw.csv --out out/clean.parquet --report out/dq_report.json
```

The included `data/sample_raw.csv` is intentionally messy (extra spaces, mixed-case emails, `"¥8,500"`, a broken date, a duplicate row, and a row with no id) so you can watch the pipeline fix and report on it.

## Example output

```
extracted 6 rows
transformed -> 4 rows
loaded -> out/clean.parquet

--- data quality ---
  in/out/dropped : 6 / 4 / 2
  duplicate ids  : 0
  highest null%  : signup_date=50%, amount=25%, id=0%
  status         : OK
```

The cleaned rows (de-duplicated, normalized, typed, with a derived `amount_tier`):

| id | name | email | amount | signup_date | amount_tier |
|----|------|-------|--------|-------------|-------------|
| 1 | 山田太郎 | taro@example.com | 12000 | 2025-01-05 | mid |
| 2 | 鈴木花子 | hanako@example.com | 8500 |  | mid |
| 3 | 佐藤一郎 | ichiro@example.com |  |  | none |
| 4 | 田中二郎 | jiro@example.com | 3200 | 2025-03-01 | low |

`out/dq_report.json` contains the full machine-readable report (row counts, per-column null rates, duplicate count, amount stats).

## How it works

| File | Responsibility |
|------|----------------|
| `pipeline.py` | CLI orchestration: extract → transform → quality report → load. |
| `transforms.py` | The transform steps. `run(df)` folds the raw frame through `PIPELINE`. |
| `checks.py` | Data-quality checks; returns a report dict and prints a summary. |
| `data/sample_raw.csv` | A deliberately messy fixture. |

Adding a step is one function plus one line in `PIPELINE` — e.g. to mask phone numbers or join a lookup table.

## Design notes

- Steps are **pure functions** so they can be unit-tested in isolation and recombined.
- Numbers are parsed into pandas' nullable `Float64` so “missing” stays distinct from `0`.
- Quality checks run on **both** the raw and cleaned frames, so the report can show what was dropped and why.
- Parquet is the default sink (typed, columnar, cheap to re-read); CSV is available with `--out out/clean.csv`.

## Requirements

Python 3.10+, `pandas`, `pyarrow` (see `requirements.txt`).
