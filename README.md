# FinSafe

**A safety-first mobile banking prototype that detects and responds to economic abuse.**

Final Year Project · BSc Computer Science (Data Science) · University of Greenwich · 2026–27

---

## The problem

Economic abuse happens when a partner or ex-partner controls someone's money: draining a joint account, taking out debt in their name, or sending abuse through payment references. Surviving Economic Abuse estimates that 4.2 million women in the UK have experienced it, and it has been recognised as domestic abuse under the Domestic Abuse Act 2021.

Banks now have a duty to respond through UK Finance's Financial Abuse Code and the FCA's Consumer Duty. Two problems remain:

- **Responses are reactive.** Most bank support starts only after a customer discloses abuse, often after large losses (Royal, Wiper and Barros Pena, 2025).
- **Apps assume the threat is a stranger.** Banking apps protect well against outsiders but very little against a partner who knows your PIN or holds your phone (Bellini et al., 2023).

FinSafe explores how a banking app could spot the warning signs early and give customers discreet ways to protect themselves.

## What FinSafe does

**For customers (Flutter app)**

| Feature | Purpose |
| --- | --- |
| Risk flags with plain-English reasons | Shows unusual activity, such as "£800 left the joint account in 3 days, 4x usual" |
| Disguise mode and quick exit | The app can look harmless, and one tap jumps to a neutral screen |
| Encrypted evidence vault | A timestamped log of suspicious activity, exportable to PDF |
| Private safety pot | Savings hidden from joint account views, with no notifications |
| Message shield | Hides abusive payment references behind a tap |

**For banks (Streamlit dashboard)**

Flagged accounts with explanations and safe-contact guidance, showing how a bank could act earlier.

## What it detects

Six research-grounded patterns of financial control in transaction data:

1. Joint account draining
2. Salary diversion
3. Coerced debt
4. Financial restriction
5. Payment harassment (micro-payments carrying messages)
6. Post-separation abuse

## Architecture

```mermaid
flowchart LR
    A[Flutter app] --> B[FastAPI backend]
    D[Streamlit bank dashboard] --> B
    B --> C[ML service<br/>XGBoost, Isolation Forest, SHAP]
    B --> E[(PostgreSQL<br/>encrypted fields)]
    B --> F[Simulated bank data<br/>synthetic + Berka baseline]
```

## Tech stack

| Layer | Tools |
| --- | --- |
| Mobile app | Flutter (Dart) |
| Backend | FastAPI (Python), PostgreSQL |
| Machine learning | pandas, scikit-learn, XGBoost, SHAP |
| NLP | Hugging Face Transformers, Detoxify |
| Dashboard | Streamlit |

## Data

No real abuse data is used. FinSafe builds a **labelled synthetic dataset**:

- **Baseline:** the public, anonymised Berka (PKDD '99) bank dataset, adapted to UK-style spending
- **Abuse layer:** a Python generator injects the six patterns into a share of joint accounts, each grounded in published research
- **Text:** the public Jigsaw Toxic Comment dataset plus short payment-reference examples

See [`data/README.md`](data/README.md) for sources, method and limitations.

## Repository structure

```
finsafe/
├── app/            Flutter mobile app
├── backend/        FastAPI API and database models
├── dashboard/      Streamlit bank dashboard
├── data/           Raw and processed data, plus the synthetic data generator
├── models/         Feature engineering, training and saved models
├── notebooks/      Exploration and analysis
├── docs/           Requirements, threat model and design notes
└── report/         Final report drafts
```

## Evaluation

| Method | What it measures |
| --- | --- |
| Model metrics | Precision, recall, F1, ROC-AUC on held-out synthetic data |
| Security walkthrough | Which threat-model attacks the app resists |
| Usability study | Task success and System Usability Scale (SUS) with student volunteers |
| Expert review | Fit with recent UK research recommendations |

## Status

🚧 In development (December 2026 – April 2027)

- [x] Proposal and research plan
- [ ] Synthetic dataset
- [ ] Detection models
- [ ] App MVP
- [ ] Evaluation
- [ ] Final report

## Ethics

This project involves no real customer data and no vulnerable participants. Usability testing uses fictional scenarios with adult volunteers under University of Greenwich ethics approval.

If you are affected by economic abuse in the UK, the Financial Support Line run by Money Advice Plus with Surviving Economic Abuse offers free specialist help: **0808 196 8845**.

## Key references

- Bellini, R. (2023) *Paying the price: when intimate partners use technology for financial harm*. CHI '23.
- Bellini, R. et al. (2023) *The digital-safety risks of financial technologies for survivors of intimate partner violence*. USENIX Security '23.
- Bhattacharya, A. et al. (2024) *Shortchanged: uncovering and analyzing intimate partner financial abuse in consumer complaints*. CHI '24.
- Royal, K., Wiper, C. and Barros Pena, B. (2025) *Designing out economic abuse in the UK banking industry: a call to action*. Northumbria University.

## Author

**Fatima Waseem** · [GitHub](https://github.com/FatimaWaseem1)

## License

MIT. See [LICENSE](LICENSE).
