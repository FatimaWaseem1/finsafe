"""Turn the raw Berka (PKDD '99) CSVs into a clean, UK-style baseline of joint accounts.

Output: data/processed/baseline.parquet with the columns data/generate.py expects:
    account_id, date, amount, holder, category, reference

Usage (from the repo root):
    python data/prepare_berka.py
    python data/prepare_berka.py --raw data/raw/berka --scale 0.1

Assumptions, stated in the report:
- Joint account = an account with an OWNER and at least one DISPONENT in disp.csv.
- Amounts are scaled from CZK to GBP-like values with one fixed factor (default 0.1).
  This is a realism scaling, not a historical exchange rate.
- Berka does not record which holder made each transaction, so each one is
  attributed to "victim" or "partner" at random (seeded), with recurring income
  split between the two. This is a synthetic assumption.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

TABLES = ["account", "card", "client", "disp", "district", "loan", "order", "trans"]

# Berka's Czech codes -> English
TYPE_MAP = {"PRIJEM": "credit", "VYDAJ": "debit", "VYBER": "debit"}
OPERATION_MAP = {
    "VYBER KARTOU": "card_withdrawal",
    "VKLAD": "cash_deposit",
    "PREVOD Z UCTU": "transfer_in",
    "VYBER": "cash_withdrawal",
    "PREVOD NA UCET": "transfer_out",
}
KSYMBOL_MAP = {
    "POJISTNE": "insurance",
    "SLUZBY": "bank_fees",
    "UROK": "interest",
    "SANKC. UROK": "penalty_interest",
    "SIPO": "bills",
    "DUCHOD": "pension",
    "UVER": "loan_repayment",
}


def _read(path: Path) -> pd.DataFrame:
    """Read a Berka file whether it uses ';' or ',' as the separator."""
    with open(path, encoding="utf-8", errors="replace") as f:
        header = f.readline()
    sep = ";" if header.count(";") > header.count(",") else ","
    df = pd.read_csv(path, sep=sep, low_memory=False)
    df.columns = [c.strip().strip('"').lower() for c in df.columns]
    return df


def load_berka(raw_dir: str | Path) -> dict[str, pd.DataFrame]:
    """Load all 8 Berka tables from .csv or .asc files."""
    raw_dir = Path(raw_dir)
    tables = {}
    for name in TABLES:
        matches = list(raw_dir.glob(f"{name}.csv")) + list(raw_dir.glob(f"{name}.asc"))
        if not matches:
            raise FileNotFoundError(f"Could not find {name}.csv or {name}.asc in {raw_dir}")
        tables[name] = _read(matches[0])
    return tables


def parse_date(col: pd.Series) -> pd.Series:
    """Berka dates are YYMMDD integers (930101) or already ISO strings."""
    s = col.astype(str).str.strip().str.replace(".0", "", regex=False)
    if s.str.fullmatch(r"\d{6}").all():
        return pd.to_datetime("19" + s, format="%Y%m%d")
    return pd.to_datetime(s, errors="coerce")


def joint_account_ids(disp: pd.DataFrame) -> pd.Index:
    """Accounts with an owner plus at least one disponent (a second person with access)."""
    types = disp.groupby("account_id")["type"].agg(lambda t: set(t.str.upper()))
    return types[types.apply(lambda t: "OWNER" in t and "DISPONENT" in t)].index


def categorise(trans: pd.DataFrame) -> pd.Series:
    """Map Berka operation and k_symbol codes to simple UK-style categories."""
    k = trans["k_symbol"].astype(str).str.strip().map(KSYMBOL_MAP)
    op = trans["operation"].astype(str).str.strip().map(OPERATION_MAP)
    cat = k.fillna(op).fillna("other")
    # Recurring incoming transfers from another bank are the closest thing to salary
    cat = cat.where(~((op == "transfer_in") & k.isna()), "salary")
    cat = cat.replace({"card_withdrawal": "card_spend", "transfer_out": "transfer"})
    return cat


def build_baseline(tables: dict[str, pd.DataFrame], scale: float = 0.1, seed: int = 42) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    trans = tables["trans"]
    joint = joint_account_ids(tables["disp"])
    tx = trans[trans["account_id"].isin(joint)].copy()

    tx["date"] = parse_date(tx["date"])
    direction = tx["type"].astype(str).str.strip().str.upper().map(TYPE_MAP).fillna("debit")
    tx["amount"] = np.where(direction == "credit", 1, -1) * tx["amount"].astype(float) * scale
    tx["category"] = categorise(tx)
    tx["holder"] = rng.choice(["victim", "partner"], size=len(tx))
    tx["reference"] = ""

    out = tx[["account_id", "date", "amount", "holder", "category", "reference"]]
    return out.sort_values(["account_id", "date"]).reset_index(drop=True)


def summary(tables: dict[str, pd.DataFrame], baseline: pd.DataFrame) -> str:
    joint = baseline["account_id"].nunique()
    total = tables["account"]["account_id"].nunique()
    lines = [
        f"Accounts in Berka:        {total:,}",
        f"Joint accounts:           {joint:,} ({joint / total:.1%})",
        f"Transactions kept:        {len(baseline):,}",
        f"Date range:               {baseline['date'].min():%Y-%m-%d} to {baseline['date'].max():%Y-%m-%d}",
        "Transactions by category:",
        baseline["category"].value_counts().to_string(),
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Build the FinSafe baseline from raw Berka files.")
    parser.add_argument("--raw", default="data/raw/berka", help="Folder with the 8 Berka files")
    parser.add_argument("--out", default="data/processed/baseline.parquet")
    parser.add_argument("--scale", type=float, default=0.1, help="CZK to GBP-like scaling factor")
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()

    tables = load_berka(args.raw)
    baseline = build_baseline(tables, scale=args.scale, seed=args.seed)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    baseline.to_parquet(args.out, index=False)
    print(summary(tables, baseline))
    print(f"\nSaved {args.out}")
