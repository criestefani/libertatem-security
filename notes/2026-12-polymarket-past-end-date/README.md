# 3,278 Polymarket markets past their end date with no proposed answer

Data and script behind the Libertatem Research note
[Past the end date doesn’t mean late](https://libertatem.pro/research/polymarket-past-end-date/) (23 December 2026).

Every open Polymarket market that was more than 48 hours past its listed end date (and kickoff, for sports) on
23 December 2026 at 16:50 UTC, except corner markets: 3,411 in total, 3,278 of them with no answer proposed to the oracle.

## Files

| File | What it is |
|---|---|
| `past-end-date.csv` | One row per market: `condition_id`, `slug`, `event`, `end_date_utc`, `kickoff_utc`, `created_utc`, `volume_usd` (lifetime, from the API), `oracle`, `state`, `group`, `latest_date_in_rules`. |
| `check_overdue.py` | Rebuilds the tables from the file. With `--live N` it re-reads N random markets from Polymarket's public API and compares them. Read-only, standard library only, no key. |

`oracle` is `uma` (read through the UMA adapter), `aggregator` (OracleAggregator contract) or empty.

`state`, read on Polygon: `no_proposal`, `proposal` (in progress), `resolved_onchain` (paid out on chain, still open in the
API), `disputed_asked_again` (no new proposal yet), `no_request_found`.

`group`: `not_due_checked` (six events whose rules we read and confirmed are not due), `later_date_in_rules` (the rules
name a date after 23 December 2026; whether the answer is already public was not checked), `event_ahead`,
`match_postponed`, `match_cancelled`, `match_finished`, `match_no_status` (all from the API), `other`.

```
python3 check_overdue.py --live 200
```

## Limits

Volume counts every trade since the market opened; it is not money waiting. `latest_date_in_rules` is the latest full date
a script found in the rule text, and it can be a fallback date. States change: this is one reading.

The compilation is CC BY 4.0 and the script is MIT (see `LICENSE.md`). Market names are Polymarket's.

**Correction, 26 December:** the volume in Polymarket’s API counts shares, not dollars. A share pays at most $1, so the “$ traded” figures in this note are share counts, and what people paid was less. [How we checked](https://libertatem.pro/research/polymarket-challenge-window/).
