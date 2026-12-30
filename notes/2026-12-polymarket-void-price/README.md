# Who writes Polymarket's payout price when a game is called off

Data and script behind the Libertatem Research note
[When a game is called off, one account writes Polymarket’s payout price. The only address set to dispute it is a dead one](https://libertatem.pro/research/polymarket-void-price/) (30 December 2026).

Since 8 December 2026, when UMA settles a question on Polymarket's new contracts as 50-50 (P3), the module that carries UMA's answers
(`0x000012e0009c84078c4924fba808A41b9f67527f` on Polygon) waits for an authorized account to write the payout.
These files list every payout written that way up to 30 December 2026, 14:57 UTC, and who could dispute it.

## Files

| File | What it is |
|---|---|
| `void-prices.csv` | One row for each of the 1,885 payouts: market, rule (`equal_split` is 50-50, `lfmp` is the last fair market price), price of the first outcome, time of UMA's answer, time the price was written and made final, volume, last trade before UMA's answer (`lfmp` markets only), and both transactions. Eight markets aren't in Polymarket's API. |
| `config-sample.csv` | Window, disputers, finalizer, arbitrator and reporters of 2,000 random requests, out of the 466,137 resolved on the new contracts in the period. |
| `check_void_prices.py` | Rebuilds the figures. With `--live N` it re-reads N random payouts from a public Polygon node. Read-only, standard library only, no key. |

```
python3 check_void_prices.py
python3 check_void_prices.py --live 20
```

## Limits

This shows who is trusted with the price. It isn't a bug report, and it doesn't show that any price was unfair.
The last trade before UMA's answer isn't the cut-off that Polymarket's documentation describes, so a gap isn't evidence of a mistake.
We don't know who controls the account that writes the prices. Volume is in shares, not dollars, and rounded per market.

The compilation is CC BY 4.0 and the script is MIT (see `LICENSE.md`).
