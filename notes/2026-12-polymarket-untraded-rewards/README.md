# Rewards for answers on Polymarket markets nobody traded

Data and script behind the Libertatem Research note
[In December, about half of the rewards for answering Polymarket’s questions went to markets nobody traded](https://libertatem.pro/research/polymarket-untraded-rewards/) (27 December 2026).

Every undisputed, settled answer on UMA's ManagedOptimisticOracleV2 (Polygon, `0x2C0367a9DB231dDeBd88a94b4f6461a6e47C58B1`)
proposed between 1 December 2026, 00:00 UTC, and 25 December 2026, 00:00 UTC: 500,462 answers and $496,995.30 in rewards.
98.1% of them were matched to a market in Polymarket's public API.

## Files

| File | What it is |
|---|---|
| `rewards-by-volume.csv` | Answers and rewards by shares traded in the market, with the answers that could not be matched in their own row. |
| `rewards-by-subject.csv` | Matched answers by the fee category in Polymarket's API. |
| `rewards-by-sports-type.csv` | Matched sports answers by market type. |
| `rewards-daily.csv` | One row per UTC day (24). All undisputed answers. |
| `rewards-by-proposer.csv` | One row per address (164). All undisputed answers. |
| `no-trade-answers.csv.gz` | One row for each of the 281,435 markets with no trade: market number, time of the answer, reward, type, and the account that submitted the market. |
| `check_rewards.py` | Rebuilds the figures. `--day` recounts one day from UMA's public index; `--sample` draws untraded markets and asks Polymarket's API for their trades. Read-only, standard library only, no key. |

```
python3 check_rewards.py
python3 check_rewards.py --day 2026-12-24
python3 check_rewards.py --sample 50
```

## Limits

"No trade" means that the API reports no volume (read on 26 December 2026) and that the market is not a leg of any Combo registered
on Polygon from 15 November to 24 December 2026. It does not mean that nobody held shares: they can be issued or converted without a trade.
In a random sample of 240 of these markets on the older contracts, 10 still had shares outstanding when the answer came.
Volume counts shares, not dollars. Rewards are in USDC.e, counted as $1.

The compilation is CC BY 4.0 and the script is MIT (see `LICENSE.md`).
