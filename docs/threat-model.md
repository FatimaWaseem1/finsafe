# Threat model

FinSafe's attacker is someone close to the user, not a remote hacker (Bellini et al., 2023).

## Attacker capabilities

| ID | The attacker can... |
| --- | --- |
| T1 | Pick up the user's unlocked phone |
| T2 | Know the user's phone PIN or banking PIN |
| T3 | See notifications on the lock screen |
| T4 | Share a joint account and see its activity |
| T5 | Watch the user's screen over their shoulder |
| T6 | Check which apps are installed |
| T7 | Read emails or files the app exports |

## Defences and walkthrough results

| Threat | Defence in FinSafe | Result |
| --- | --- | --- |
| T1 | Quick exit; separate biometric lock on the vault | To test |
| T2 | Vault lock independent of the phone PIN | To test |
| T3 | No notification text reveals the app's purpose | To test |
| T4 | Safety pot and vault hidden from joint views | To test |
| T5 | Quick exit; neutral disguise screen | To test |
| T6 | Disguise mode (alternative name and icon) | To test |
| T7 | Nothing leaves the app unless the user chooses | To test |
