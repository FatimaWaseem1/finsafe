# Data

FinSafe uses no real abuse data. The dataset is built in three layers.

## 1. Baseline behaviour

- **Berka (PKDD '99) financial dataset:** real, anonymised Czech bank data with 8 tables and about 1.05 million transactions. The `disp` table links clients to accounts, which identifies joint accounts with two owners.
  - Kaggle: search "Berka dataset"
  - Or the CTU Relational Dataset Repository: https://relational.fel.cvut.cz/dataset/Financial
- **PaySim** (Kaggle): synthetic mobile-money transactions, used to inform timing and volume.

Place the downloaded files in `data/raw/`. They are git-ignored.

## 2. Injected abuse patterns

`generate.py` injects six patterns into 5–10% of joint accounts and labels each one:

| Pattern | Signal |
| --- | --- |
| Joint account draining | Large withdrawals by one holder soon after salary |
| Salary diversion | Victim's salary moved to the partner within hours, repeatedly |
| Coerced debt | New loan or card, then money flowing to the partner |
| Financial restriction | Victim's spending drops to essentials while the partner's rises |
| Payment harassment | Many 1p–£1 payments carrying short references |
| Post-separation abuse | Any pattern continuing after a simulated address change |

Each pattern is grounded in Bellini (2023) and Royal, Wiper and Barros Pena (2025).

## 3. Payment-reference text

- Jigsaw Toxic Comment Classification (Kaggle)
- A small hand-written set of short, payment-reference-style examples (UK Faster Payments references are limited to 18 characters)

## Limitations

The abuse patterns are synthetic. They are grounded in published research but cannot capture every real-world case. Validation on real data would need a bank partner and is listed as future work.
