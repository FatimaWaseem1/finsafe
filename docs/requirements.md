# Requirements

## Functional (MoSCoW)

| ID | Requirement | Priority |
| --- | --- | --- |
| FR1 | Show accounts and transactions from a simulated bank | Must |
| FR2 | Score each account for abuse risk and explain it in plain language | Must |
| FR3 | Disguise mode: alternative name and icon, plus one-tap quick exit | Must |
| FR4 | Encrypted evidence vault with timestamped entries, exportable to PDF | Must |
| FR5 | Private safety pot hidden from joint views, with no notifications | Should |
| FR6 | Message shield that hides abusive payment references | Should |
| FR7 | "Is this normal?" explanations of unusual joint-account activity | Should |
| FR8 | Bank dashboard with flagged accounts, reasons and safe-contact guidance | Should |
| FR9 | Signposting to bank specialist teams and support lines, on request | Could |
| FR10 | Connection to the TrueLayer Open Banking sandbox | Could |

## Non-functional

- **Security:** sensitive fields encrypted at rest; separate biometric lock for the vault
- **Discretion:** no notifications or lock-screen content reveal the app's purpose
- **Usability:** safety-critical tasks completable in under a minute by a first-time user
- **Explainability:** every risk flag has a human-readable reason
- **Performance:** a risk score returned within two seconds for one account
