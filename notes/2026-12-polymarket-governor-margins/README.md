# Margin-of-victory markets for governor and Senate, November 2026

Data and script behind the Libertatem Research note
[The legislature counts last: six governor markets are still open, but Vermont’s paid in nine days](https://libertatem.pro/research/polymarket-governor-margins/) (24 December 2026).

Polymarket listed margin-of-victory markets for 35 governor and 35 Senate races held in November 2026. In 25 states there is
one of each. On 24 December 2026 at 16:51 UTC both had paid in 19 of them; in Arkansas, Iowa, New Hampshire, Oregon, Tennessee
and Texas only the Senate market had paid in full.

## Files

| File | What it is |
|---|---|
| `margin-events.csv` | One row per event (70): `state`, `race`, `event_slug`, `questions`, `questions_paid`, `volume_usd` (lifetime, from the API), `last_paid_utc` (empty if not fully paid), `winning_bracket`. |
| `six-states-questions.csv` | One row per question in the 12 events of the six states (142): bracket, `condition_id`, whether it opened for trading, volume, `proposer` and `proposal_expires_utc` (empty if nobody proposed), `bond_usd`, `reward_usd`, `paid_onchain`, best bid and ask for "Yes". |
| `check_pairs.py` | Rebuilds the numbers from the files. With `--live` it re-reads the 12 events from Polymarket's public API and compares the governor and Senate rule texts. Read-only, standard library only, no key. |

```
python3 check_pairs.py --live
```

`proposer`, `bond_usd`, `reward_usd` and `paid_onchain` were read on Polygon: UMA adapter `0x69c47De9D4D3Dad79590d61b9e05918E03775f24`,
oracle `0x2C0367a9DB231dDeBd88a94b4f6461a6e47C58B1`, ConditionalTokens `0x4D97DCd97eC945f40cF65F87097ACe5EA0476045`.

## Limits

The events were found by search, so one could be missing. Alaska's governor race has no such market that we could find. Where a
state had several versions (first and final round, narrower brackets) we kept the main one. Volume counts every trade since the
market opened; it is not money waiting. States change: this is one reading.

The compilation is CC BY 4.0 and the script is MIT (see `LICENSE.md`). Market names are Polymarket's.

**Correction, 26 December:** the volume in Polymarket’s API counts shares, not dollars. A share pays at most $1, so the “$ traded” figures in this note are share counts, and what people paid was less. [How we checked](https://libertatem.pro/research/polymarket-challenge-window/).
