# How long Polymarket's Chainlink markets take to settle

Data and script behind the Libertatem Research note
[One missing minute of prices held 32 Polymarket markets for about six hours. We timed 634,838 markets to see how often that happens](https://libertatem.pro/research/polymarket-late-settlement/) (1 January 2027).

It covers every closed market tagged "Up or Down" in Polymarket's public API whose resolution source is Chainlink and whose end time
falls between 1 July and 31 December 2026 (UTC).

## Files

| File | What it is |
|---|---|
| `daily.csv` | One row per day (184): markets, median, 99th percentile and longest wait in seconds, and how many took over 2, 5, 30 and 60 minutes. |
| `late-markets.csv` | The 9,092 markets that settled more than 2 minutes after their end: slug, condition ID, whether they ran on the new contracts, end and settlement times, wait, shares traded, winner. |
| `september-9.csv` | The 1,712 markets that ended between 15:00 UTC on 9 September and 04:00 UTC on 10 September, with the time and transaction in which each start and end price was saved. Empty where the price was saved before block 93,510,000, or not in the DataStore. `collateral_held_usd` is filled for markets more than 5 minutes late. |
| `check_late.py` | Rebuilds the counts. `--live N` checks N random late markets against Polymarket's API and the settlement block on Polygon. Read-only, standard library only, no key. |

```
python3 check_late.py
python3 check_late.py --live 10
```

Times are Unix seconds, UTC. A wait is the API's `closedTime` minus `endDate`.

## Limits

Waits come from the API. We checked 600 random markets on Polygon: on the older contracts (415) the API matches the block time to the second in 408
and within 5 seconds in 7; on the new ones (185) it runs up to 14 seconds behind the block. Volume counts shares, not dollars.
We did not trace the older contracts reading the saved prices; that link rests on timing.

The compilation is CC BY 4.0 and the script is MIT (see `LICENSE.md`).
