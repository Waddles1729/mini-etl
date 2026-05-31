"""Transform step: cleaning, normalization, de-duplication, derived columns.

Each function takes and returns a DataFrame, so the pipeline stays a simple,
readable list of pure steps (see PIPELINE at the bottom).
"""
from __future__ import annotations
import pandas as pd


def trim_strings(df: pd.DataFrame) -> pd.DataFrame:
    return df.apply(lambda c: c.str.strip() if c.dtype == "object" else c)


def normalize_email(df: pd.DataFrame) -> pd.DataFrame:
    if "email" in df.columns:
        df["email"] = df["email"].str.lower().str.strip()
    return df


def parse_amount(df: pd.DataFrame) -> pd.DataFrame:
    if "amount" in df.columns:
        cleaned = df["amount"].str.replace(r"[,¥円\s]", "", regex=True).replace("", pd.NA)
        df["amount"] = pd.to_numeric(cleaned, errors="coerce").astype("Float64")
    return df


def parse_date(df: pd.DataFrame) -> pd.DataFrame:
    if "signup_date" in df.columns:
        df["signup_date"] = pd.to_datetime(df["signup_date"], errors="coerce").dt.strftime("%Y-%m-%d")
    return df


def drop_invalid(df: pd.DataFrame) -> pd.DataFrame:
    # rows without a primary key are not usable downstream
    if "id" in df.columns:
        df = df[df["id"].astype(str).str.len() > 0]
    return df


def dedupe(df: pd.DataFrame) -> pd.DataFrame:
    key = "id" if "id" in df.columns else df.columns[0]
    return df.drop_duplicates(subset=[key], keep="first")


def derive(df: pd.DataFrame) -> pd.DataFrame:
    if "amount" in df.columns:
        df["amount_tier"] = pd.cut(
            df["amount"].fillna(0),
            bins=[-1, 0, 5000, 20000, float("inf")],
            labels=["none", "low", "mid", "high"],
        )
    return df


PIPELINE = [trim_strings, normalize_email, parse_amount, parse_date, drop_invalid, dedupe, derive]


def run(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    for step in PIPELINE:
        df = step(df)
    return df.reset_index(drop=True)
