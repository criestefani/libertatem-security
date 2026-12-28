# The dispute clock on Polymarket's new contracts

Data and script behind the Libertatem Research note
[In 76 competitions, Polymarket’s new contracts came with a shorter dispute clock: 30 minutes, not two hours](https://libertatem.pro/research/polymarket-v2-dispute-clock/) (28 December 2026).

Answers proposed on UMA's ManagedOptimisticOracleV2 (Polygon, `0x2C0367a9DB231dDeBd88a94b4f6461a6e47C58B1`) between
1 October 2026, 00:00 UTC, and 25 December 2026, 00:00 UTC. The clock is the expiration recorded with each answer minus the time it was proposed.
"New contracts" are requests from `0x53703dd6129d723066b6362510e5ae2fecd48218`; "old" are all the others.

## Files

| File | What it is |
|---|---|
| `competitions.csv` | One row for each of the 125 competitions with 30 or more answers on both sides of the move: clocks before and after (`30m:6025` means 6,025 answers with 30 minutes), last request on the old contracts, first on the new. |
| `switched-by-request-day.csv` | The 76 competitions that went from 120 to 30 minutes, by the day the question was requested. |
| `disputes.csv` | Every dispute in those 76 competitions that we could match to a market (308): time from answer to dispute, outcome (`different result`, `too early` or `stood`), first and final answer, volume. `match` groups the markets of one match. |
| `windows-by-month.csv` | Clocks by month, for all answers and for answers to markets listed in Polymarket's API. |
| `time-to-final.csv` | Undisputed answers by month and clock: how many were final within 5 minutes of the deadline, and in under 18 minutes. |
| `sample.csv` | 1,000 random answers from the 76 competitions, 500 on each side, with the request ID. |
| `check_clock.py` | Rebuilds the figures. With `--live` it re-reads `sample.csv` from UMA's public index. Read-only, standard library only, no key. |

```
python3 check_clock.py
python3 check_clock.py --live
```

## Limits

October and November are a random sample of about one answer in ten, chosen by the hash of the question, wherever a market had to be identified
(`competitions.csv`, `switched-by-request-day.csv`, `sample.csv` and the "listed in the API" rows). December, the disputes and the "all answers" rows are complete.
The "all answers" rows include about 94,000 answers, from 26 October to 21 November, to market numbers that the API doesn't list. They look like tests before the launch.
Volume is in shares, not dollars. Nothing here shows that a shorter clock let a wrong answer through.

The compilation is CC BY 4.0 and the script is MIT (see `LICENSE.md`).
