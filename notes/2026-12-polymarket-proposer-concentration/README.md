# Who answers Polymarket's oracle questions

Data and script behind the Libertatem Research note
[361 addresses can answer for Polymarket. One of them gives 44% of the answers](https://libertatem.pro/research/polymarket-proposer-concentration/) (25 December 2026).

Every request with a proposal on UMA's ManagedOptimisticOracleV2 (Polygon, `0x2C0367a9DB231dDeBd88a94b4f6461a6e47C58B1`) between
26 September 2026, 00:00 UTC, and 25 December 2026, 00:00 UTC: 2,846,341 proposals. All came from three Polymarket contracts.

## Files

| File | What it is |
|---|---|
| `proposers.csv` | One row per address (380): the 263 that proposed and the 117 on the list that were not the proposer of any answer. `disputed`, `overturned` (the oracle settled on something other than the proposed answer), `rewards_usdc` (only proposals that stood), `peak_bond_usdc` (most bond posted at one time, without the $250 final fee), first and last day, `shared_owner` (public `owner()`, only when it owns two or more listed contracts). |
| `daily.csv` | One row per UTC day (90): proposals, active addresses, proposals by the largest address and by the ten largest of the period. |
| `api-samples.csv` | Six random samples of 200 proposals: how many transactions went to the Proposer API contract (`0x632da7ecad445c090dafe1b03c24c113bd0edd13`), to the oracle directly, or to another contract. |
| `check_proposers.py` | Rebuilds the figures. With `--live DAY` it recounts one day from UMA's public index and compares. Read-only, standard library only, no key. |

```
python3 check_proposers.py
python3 check_proposers.py --live 2026-12-24
```

The list was read from `0x9F35885CE8f67a942D7B2f4Fbf937987DA08c463` at block 99,674,619 (25 December 2026).

## Limits

Counts are answers, not dollars at stake. Addresses can share an operator without showing it on-chain. An answer is only
overturned if somebody disputes it, so a wrong answer nobody noticed counts as correct. Rewards are gross. Nothing here suggests
wrongdoing by any address.

The compilation is CC BY 4.0 and the script is MIT (see `LICENSE.md`).
