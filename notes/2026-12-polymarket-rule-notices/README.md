# What Polymarket clarifies after a market is created

Data and script behind the Libertatem Research note
[33,049 rule notices, 29,041 edits: what Polymarket clarifies after a market is created](https://libertatem.pro/research/polymarket-rule-notices/)
(19 December 2026).

Period: 2026-08-25 17:16 UTC to 2026-12-16 20:45 UTC. Source: `AncillaryDataUpdated` events from four Polymarket UMA
adapter contracts on Polygon.

| Figure | Value |
|---|---|
| Notices (events) | 33,049 |
| Edits (distinct question + text) | 29,041 |
| Questions | 27,119 |
| Distinct texts | 649 |
| Texts that reached 25 or more questions | 50, covering 26,181 edits (90.2%) |

## Files

| File | What it is |
|---|---|
| `rule-notice-texts.csv` | One row per distinct text: `rank`, `category` (only for texts on 25 or more questions, assigned by hand), `questions`, `notices`, `first_seen_utc`, `last_seen_utc`, `text`. |
| `count_notices.py` | Counts notices and edits for any block range from a public Polygon node. Read-only, standard library only, no key. |

Categories: `source` (which source counts, no data, wrong data, outage), `scope`, `silent` (says only that the rules or
language were updated for clarity), `moved`, `ops`, `deadline`, `applied`, `align`.

```
python3 count_notices.py --from-block 98888568 --to-block 98890399
```

## Limits

Added 20 December 2026: 9,201 of the 13,104 corner markets in the two largest texts already had a 50-50 clause for
missing data in their original rules. See [2026-12-polymarket-corner-markets](../2026-12-polymarket-corner-markets).

The archive is a minimum, not a census: some block ranges failed to load in earlier sweeps. Changes made only on the
website are not here. Public nodes are slow on these logs; the script asks for 100 blocks at a time and never skips a
range silently.

Our compilation is CC BY 4.0 and the script is MIT (see `LICENSE.md`). The notice texts are Polymarket's.
