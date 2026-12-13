# Polymarket's disputes moved to UMA's managed oracle

Data and scripts behind the Libertatem Research note
[Polymarket’s disputes moved to UMA’s managed oracle: 27.4% of disputed proposals are reversed, not 12.1%](https://libertatem.pro/research/polymarket-disputes-moved-oracles/)
(13 December 2026).

## The finding

From Polygon block 80,944,963 (29 Dec 2025, 11:52 UTC) to block 98,944,963 (13 Dec 2026, 00:49 UTC), UMA's two
optimistic oracles on Polygon recorded 4,747 `DisputePrice` events:

| Oracle | Address | Events |
|---|---|---|
| UMA `OptimisticOracleV2` (original) | `0xee3afe347d5c74317041e2618c49534daf887c24` | 403 |
| UMA `ManagedOptimisticOracleV2` (ERC-1967 proxy) | `0x2c0367a9db231ddebd88a94b4f6461a6e47c58b1` | 4,344 |

The original oracle's last dispute event is at block 97,484,949 (17 Nov 2026). Since March 2026 the managed oracle
holds 96.5% of the events. A scanner that reads only the original oracle sees an empty list.

Counting both oracles and both resolution paths, the final answer reversed 1,069 of 3,908 disputed proposals
(27.4%, 95% Wilson interval 26.0% to 28.8%). Counting only the original oracle gives 40 of 331 (12.1%), which is
what our own tracker (PM Intel) published until 13 December 2026. The two files we published before the fix are
included for the record.

## Files

| File | What it is |
|---|---|
| `data/dispute-events.csv` | Every `DisputePrice` event on both oracles in the window: block, time, oracle, requester, tx hash, log index, `question_id = keccak256(ancillaryData)`, identifier, proposed price. 4,747 rows. |
| `data/flip-pairs.csv` | Each disputed question paired with its final on-chain answer: first disputed cycle in the window, resolution path, Gamma market id, category, proposed and final price, status (`flipped`, `confirmed`, `split`, `unknown`). 4,106 rows. |
| `data/disputes-by-month.csv` | Events per month (UTC) and oracle, and how many came from `PolymarketOOReporter`. |
| `data/reversal-by-category.csv` | The note's table. Written by `rebuild_table.py`. |
| `data/disputed-questions-30d-2026-12-13.csv` | Questions with a dispute in the 30 days to 13 Dec 2026, 19:04 UTC, with their state at that time (final answer on-chain or not, OOv2 state of the last disputed request, first or second dispute). 523 rows. |
| `published-before-uma-flip-rate-2026-12-12.json` | Our reversal-rate artifact as published on 12 Dec 2026, 09:25 UTC (original oracle only). |
| `published-before-live-disputes-2026-12-12.json` | Our recent-disputes artifact as published on 12 Dec 2026, 21:20 UTC (0 disputes, 0 logs). |
| `rebuild_table.py` | Rebuilds every number in the note from the CSV files. No network. |
| `fetch_disputes.py` | Re-collects `data/dispute-events.csv` from a public Polygon RPC (no API key). |

All files hold contract addresses, transaction hashes and public market identifiers only. Proposer and disputer
addresses are left out on purpose.

## Reproduce

Python 3.9 or later, standard library only.

```
python3 rebuild_table.py                      # all tables, from data/
python3 fetch_disputes.py                     # re-collect the events (about 180 RPC calls)
diff <(sort data/dispute-events.csv) <(sort dispute-events.fetched.csv)
```

## Method

1. **Disputes.** `DisputePrice(address indexed requester, address indexed proposer, address indexed disputer, bytes32 identifier, uint256 timestamp, bytes ancillaryData, int256 proposedPrice)`,
   topic0 `0x5165909c3d1c01c5d1e121ac6f6d01dda1ba24bc9e1f975b5a375339c15be7f3`, from both oracle addresses.
2. **Requester.** Topic 1 tells where the final answer appears.
   - CTF adapter contracts used by Polymarket (in this window: `0x65070be91477460d8a7aeeb94ef92fe056c2f2a7`,
     `0x69c47de9d4d3dad79590d61b9e05918e03775f24`, `0x2f5e3684cb1f318ec51b00edba38d79ac2c0aa9d`,
     `0x6a9d222616c90fca5754cd1333cfd9b7fb6a4f74`, `0x157ce2d672854c848c9b79c49a8cc6cc89176a49`):
     `questionID = keccak256(ancillaryData)`, final answer in
     `QuestionResolved(bytes32 indexed questionID, int256 indexed settledPrice, uint256[] payouts)`,
     topic0 `0x566c3fbdd12dd86bb341787f6d531f79fd7ad4ce7e3ae2d15ac0ca1b601af9df`, on the adapter.
   - `PolymarketOOReporter`, ERC-1967 proxy `0x53703dd6129d723066b6362510e5ae2fecd48218` (implementation
     `0x7064116a719f4e2dc7ef92d54a52cd3076c43ca4`, verified on Sourcify). Ancillary data is JSON. Request ID from
     `getRequestId(bytes32 identifier, bytes ancillaryData)`; final answer in
     `RequestResolved(bytes32 indexed requestId, uint256 indexed requestTimestamp, int256 outcome)`,
     topic0 `0xf90cfb6e6e4a1d80aaf0d4c187351de7da1873909a712c23b7858bf65f22288f`, on the reporter.
   - Four other requester contracts filed 19 events (17 questions), all on the original oracle. We could not tie them
     to Polymarket, so they are excluded from the pairs.
3. **Reversal.** The proposed price of the first disputed cycle in the window differs from the final price.
   Prices are in units of 1e18. A 50/50 answer (0.5e18, 192 cases) and prices outside 0, 0.5 and 1 (6 cases) are
   left out of both numerator and denominator.
4. **Category.** A keyword classifier on the market title (from the ancillary data). Not Polymarket's taxonomy.
   "Other" is the residual bucket.

## Checks we ran

- `fetch_disputes.py` is independent of our production scanner. It returned the same 4,747 events.
- All 4,106 pairs in `flip-pairs.csv` join to `dispute-events.csv` on question ID, block and proposed price.
- 52 final answers chosen at random (40 adapter, 12 reporter) were read again from the chain; all matched.
- Contract identity: the original oracle is listed in UMA's Polygon deployment file
  (`packages/core/networks/137.json`); the managed oracle's implementation
  (`0x8c7556a42135f6a74d096d5992b33d5ebe0a5f76`, `ManagedOptimisticOracleV2`) and the reporter's implementation are
  exact matches on Sourcify.

## Limits

- 4,747 events cover 4,304 disputed questions. 4,106 have a final answer inside the window, 181 do not, 17 are
  excluded (see above).
- A reversal is a fact about the process. It does not say who was right and is not a forecast for any market.
- Small categories (Crypto, 91; Tech/Space, 17) are directional.

## Contact

Questions or corrections: security@libertatem.pro
([PGP key](https://libertatem.pro/pgp.txt)).
