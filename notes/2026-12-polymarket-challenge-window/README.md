# How long you have to dispute a Polymarket answer

Data and script behind the Libertatem Research note
[Two hours to dispute, says the help page. In December, two thirds of Polymarket’s answers had less](https://libertatem.pro/research/polymarket-challenge-window/) (26 December 2026).

Every proposal on UMA's ManagedOptimisticOracleV2 (Polygon, `0x2C0367a9DB231dDeBd88a94b4f6461a6e47C58B1`) between
1 December 2026, 00:00 UTC, and 25 December 2026, 00:00 UTC: 500,735. The window is the expiration recorded with the proposal
minus the time it was made. 98.1% of the proposals were matched to a market in Polymarket's public API; 490,931 markets had an answer that stood.

## Files

| File | What it is |
|---|---|
| `windows-daily.csv` | One row per UTC day (24): proposals and how many had 10, 15, 30, 60 or 120 minutes. All proposals. |
| `by-volume.csv` | Matched markets by shares traded: windows, bonds, markets with a disputed or rejected answer, answers by the largest proposer. |
| `windows-by-type.csv` | Matched markets by the fee category in Polymarket's API. |
| `markets-100k-shares.csv` | One row for each of the 3,963 matched markets with 100,000 shares or more. |
| `proposers-by-volume.csv` | One row per address (165): answers that stood and shares traded in those markets. |
| `settled-by-month.csv` | Undisputed answers, 26 September to 24 December: how many were final in under 110 and under 18 minutes. |
| `settled-after-window.csv` | Undisputed answers by window: how many were final within 5 minutes of the deadline, and more than 30 minutes after it. |
| `check_windows.py` | Rebuilds the figures. With `--live DAY` it recounts one day from UMA's public index and compares. Read-only, standard library only, no key. |

```
python3 check_windows.py
python3 check_windows.py --live 2026-12-24
```

## Limits

Volume is the API's figure, read on 26 December 2026. It counts shares, not dollars, and every trade since the market opened.
When a market had more than one proposal, its row uses the last one that stood. `bond_usdc` leaves out UMA's $250 final fee.
Nothing here shows that a short window let a wrong answer through.

The compilation is CC BY 4.0 and the script is MIT (see `LICENSE.md`).
