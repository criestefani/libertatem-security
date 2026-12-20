# 13,104 Polymarket corner markets that waited for a number

Data and script behind the Libertatem Research note
[13,104 corner markets, five trades and a three-month wait for 50-50](https://libertatem.pro/research/polymarket-corner-markets/)
(20 December 2026).

On 3 and 4 December 2026 Polymarket posted the same rule clarification to 13,104 football corner markets whose matches
were already over. This folder lists every one of them with its result as of 20 December 2026.

| Figure | Value |
|---|---|
| Markets / matches | 13,104 / 1,085 |
| Resolved by 20 December 2026 | 10,223 |
| Resolved 50-50 | 9,270 |
| Already had a no-data clause (24 or 48 hours) | 9,201 |
| Trades ever recorded | 5 (17.94 contracts, $14.51) |

## Files

| File | What it is |
|---|---|
| `corner-markets.csv` | One row per market: `condition_id`, `slug`, `competition`, `kickoff_utc`, `no_data_clause_hours` (24, 48 or empty, from the original rules), `notice_utc`, `notice_tx`, `proposed_utc` (when the answer was proposed to the UMA oracle; empty if none), `resolved_utc`, `result` (`50-50`, `first` or `second` outcome, `open`). |
| `check_corners.py` | Reads trades (Polymarket data API) and payouts (ConditionalTokens on Polygon) again and compares them with the file. Read-only, standard library only, no key. |

```
python3 check_corners.py --sample 500
```

## Limits

The notice went to markets that were already unresolved, so they are not a random sample of corner markets. A 50-50
result means the proposer found no acceptable count; we did not search for corner data match by match. Markets listed as
`open` may have resolved since: the script reports those separately.

The compilation is CC BY 4.0 and the script is MIT (see `LICENSE.md`). Market names are Polymarket's.
