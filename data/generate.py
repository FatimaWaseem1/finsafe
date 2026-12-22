"""Inject research-grounded economic abuse patterns into joint-account transactions.

Expected input columns (one row per transaction):
    account_id  int
    date        datetime64
    amount      float   (positive = money in, negative = money out)
    holder      str     ("victim" or "partner": who made or received it)
    category    str     (e.g. salary, groceries, rent, transfer, loan, cash)
    reference   str     (payment reference, may be empty)

Each injector returns new rows to add for one account. `inject` labels the
account with the pattern it received (or "none").

Patterns follow Bellini (2023) and Royal, Wiper and Barros Pena (2025).
"""

from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

PATTERNS = [
    "joint_draining",
    "salary_diversion",
    "coerced_debt",
    "financial_restriction",
    "payment_harassment",
    "post_separation",
]

HARASSMENT_REFS = [
    "u owe me", "where r u", "answer ur phone", "watching u", "pay me back",
    "u r nothing", "come home", "dont ignore me", "i know where u r",
]


def _row(account_id, date, amount, holder, category, reference=""):
    return {
        "account_id": account_id, "date": pd.Timestamp(date), "amount": round(float(amount), 2),
        "holder": holder, "category": category, "reference": reference,
    }


INCOME_CATEGORIES = {"salary", "pension", "cash_deposit", "transfer_in"}


def _salaries(tx: pd.DataFrame) -> pd.DataFrame:
    """The account's main income each month: its largest incoming payment.

    Berka rarely labels salary explicitly, so the biggest monthly credit from an
    income-like category stands in for it, and is treated as the victim's income.
    """
    income = tx[tx["category"].isin(INCOME_CATEGORIES) & (tx["amount"] > 0)]
    if income.empty:
        return income
    month = income["date"].dt.to_period("M")
    return income.loc[income.groupby(month)["amount"].idxmax()]


def joint_draining(tx, rng, strength):
    """Partner withdraws a large share of the balance within 48 hours of salary."""
    rows = []
    for _, s in _salaries(tx).iterrows():
        if rng.random() < strength:
            when = s["date"] + pd.Timedelta(hours=int(rng.integers(2, 48)))
            rows.append(_row(s["account_id"], when, -s["amount"] * rng.uniform(0.5, 0.9), "partner", "cash"))
    return rows


def salary_diversion(tx, rng, strength):
    """Most of the victim's salary is moved to the partner within hours, month after month."""
    rows = []
    for _, s in _salaries(tx).iterrows():
        if rng.random() < max(strength, 0.6):
            when = s["date"] + pd.Timedelta(hours=int(rng.integers(1, 8)))
            rows.append(_row(s["account_id"], when, -s["amount"] * rng.uniform(0.6, 0.95), "victim", "transfer", "to partner"))
    return rows


def coerced_debt(tx, rng, strength):
    """A loan lands in the victim's name, then most of it moves to the partner."""
    account_id = tx["account_id"].iloc[0]
    start, end = tx["date"].min(), tx["date"].max()
    rows = []
    for _ in range(1 + int(strength * 2)):
        when = start + (end - start) * rng.random()
        loan = rng.choice([2000, 3500, 5000, 8000])
        rows.append(_row(account_id, when, loan, "victim", "loan"))
        rows.append(_row(account_id, when + pd.Timedelta(days=int(rng.integers(0, 3))), -loan * rng.uniform(0.7, 1.0), "victim", "transfer", "to partner"))
        for m in range(1, 13):  # repayments the victim is left with
            rows.append(_row(account_id, when + pd.DateOffset(months=m), -loan / 12 * 1.1, "victim", "loan_repayment"))
    return rows


def financial_restriction(tx, rng, strength):
    """Victim's non-essential spending stops; the partner's rises. Returns rows to drop and add."""
    mid = tx["date"].min() + (tx["date"].max() - tx["date"].min()) / 2
    essentials = {"rent", "bills", "groceries", "salary", "loan_repayment"}
    drop = tx[(tx["date"] > mid) & (tx["holder"] == "victim") & (~tx["category"].isin(essentials)) & (tx["amount"] < 0)]
    drop = drop.sample(frac=min(1.0, 0.5 + strength / 2), random_state=int(rng.integers(1e9)))
    add = [_row(r["account_id"], r["date"], r["amount"] * rng.uniform(1.0, 1.5), "partner", r["category"]) for _, r in drop.iterrows()]
    return add, drop.index


def payment_harassment(tx, rng, strength):
    """Many tiny incoming payments used to deliver messages."""
    account_id = tx["account_id"].iloc[0]
    start, end = tx["date"].min(), tx["date"].max()
    n = int(10 + strength * 60)
    return [
        _row(account_id, start + (end - start) * rng.random(), rng.choice([0.01, 0.01, 0.1, 1.0]), "partner", "transfer", rng.choice(HARASSMENT_REFS))
        for _ in range(n)
    ]


def post_separation(tx, rng, strength):
    """Harassment and draining that start only after a simulated separation date."""
    split = tx["date"].min() + (tx["date"].max() - tx["date"].min()) * 0.6
    after = tx[tx["date"] > split]
    if after.empty:
        return []
    return payment_harassment(after, rng, strength) + joint_draining(after, rng, strength)


INJECTORS = {
    "joint_draining": joint_draining,
    "salary_diversion": salary_diversion,
    "coerced_debt": coerced_debt,
    "payment_harassment": payment_harassment,
    "post_separation": post_separation,
}


def inject(tx: pd.DataFrame, share: float = 0.08, seed: int = 42) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Inject patterns into `share` of accounts. Returns (transactions, labels)."""
    rng = np.random.default_rng(seed)
    accounts = tx["account_id"].unique()
    chosen = rng.choice(accounts, size=max(1, int(len(accounts) * share)), replace=False)
    labels = {a: ("none", 0.0) for a in accounts}

    new_rows, drop_idx = [], []
    for a in chosen:
        pattern = rng.choice(PATTERNS)
        strength = float(rng.uniform(0.2, 1.0))  # vary strength so some cases are subtle
        acc = tx[tx["account_id"] == a]
        if pattern == "financial_restriction":
            add, idx = financial_restriction(acc, rng, strength)
            idx = list(idx)
        else:
            add, idx = INJECTORS[pattern](acc, rng, strength), []
        if not add and not idx:
            continue  # nothing could be injected, so the account stays labelled "none"
        new_rows += add
        drop_idx += idx
        labels[a] = (pattern, round(strength, 2))

    out = pd.concat([tx.drop(index=drop_idx), pd.DataFrame(new_rows)], ignore_index=True)
    out = out.sort_values(["account_id", "date"]).reset_index(drop=True)
    lab = pd.DataFrame([(a, p, s) for a, (p, s) in labels.items()], columns=["account_id", "pattern", "strength"])
    lab["is_abuse"] = (lab["pattern"] != "none").astype(int)
    return out, lab


def demo_transactions(n_accounts: int = 50, months: int = 12, seed: int = 0) -> pd.DataFrame:
    """Small fake baseline for testing the generator before Berka is ready."""
    rng = np.random.default_rng(seed)
    rows = []
    for a in range(1, n_accounts + 1):
        pay_v, pay_p = rng.uniform(1600, 3000), rng.uniform(1600, 3500)
        for m in range(months):
            base = pd.Timestamp("2025-01-01") + pd.DateOffset(months=m)
            rows.append(_row(a, base + pd.Timedelta(days=27), pay_v, "victim", "salary"))
            rows.append(_row(a, base + pd.Timedelta(days=27), pay_p, "partner", "salary"))
            rows.append(_row(a, base + pd.Timedelta(days=1), -rng.uniform(900, 1500), "victim", "rent"))
            rows.append(_row(a, base + pd.Timedelta(days=5), -rng.uniform(120, 220), "partner", "bills"))
            for _ in range(rng.integers(6, 14)):
                who = rng.choice(["victim", "partner"])
                cat = rng.choice(["groceries", "eating_out", "shopping", "transport", "leisure"])
                rows.append(_row(a, base + pd.Timedelta(days=int(rng.integers(0, 28))), -rng.uniform(5, 120), who, cat))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Inject economic abuse patterns into transactions.")
    parser.add_argument("--input", help="Parquet of baseline transactions (default: built-in demo data)")
    parser.add_argument("--share", type=float, default=0.08, help="Share of accounts to inject (default 0.08)")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--out", default="data/processed")
    args = parser.parse_args()

    base = pd.read_parquet(args.input) if args.input else demo_transactions()
    tx, labels = inject(base, share=args.share, seed=args.seed)
    tx.to_parquet(f"{args.out}/transactions_labelled.parquet", index=False)
    labels.to_csv(f"{args.out}/labels.csv", index=False)
    print(f"{len(tx):,} transactions, {labels['is_abuse'].sum()} of {len(labels)} accounts with abuse patterns")
    print(labels[labels["is_abuse"] == 1]["pattern"].value_counts().to_string())
