# Polymarket markets settled on Chainlink prices

Data and script behind the Libertatem Research note
[117,150 Polymarket markets settled on a Chainlink price in a month. We compared every price with Chainlink’s signed reports, and all match](https://libertatem.pro/research/polymarket-chainlink-settlement/) (31 December 2026).

Every market settled by Polymarket's ChainlinkReporterModule (Polygon, `0xc12EC12E0000326890Ca5560dEf5EB5C22b16814`)
from block 98,250,000 (30 November 2026, 23:14 UTC) to block 100,020,239 (31 December 2026, 16:51 UTC), and every price
saved for the assets set up in it, from 10,000 blocks earlier.

## Files

| File | What it is |
|---|---|
| `settlements.csv.gz` | One row per market (117,150): request ID, asset, duration, start time, both prices, side paid, block, and shares traded as Polymarket's API reports them (empty for six markets the API did not return). |
| `prices.csv.gz` | One row per saved price (90,286): asset, Chainlink feed ID, time, price, seconds by which the signed report is stamped later than that time, block, and the transaction that carries the signed report. |
| `binance-sample.csv` | Random sample of 1,200 settled crypto markets, with the average of 60 one-second Binance closing prices (USDT pairs) before the start and the end. |
| `check_settlements.py` | Rebuilds the counts. `--live N` checks N random markets on a public Polygon node: the settlement event, the two saved prices, and Chainlink's `ReportVerified` event in the same transactions. Read-only, standard library only, no key. |

```
python3 check_settlements.py
python3 check_settlements.py --live 10
```

Prices are integers with 18 decimals. Times are Unix seconds, UTC.

## The September prices

The note says two manually saved prices very likely settled markets on the older contracts. What that rests on:

- Transaction `0x046985012c1de549f10fd96740250f4e50b5c3ec451ef6391af556f02fec1afd` (10 September 2026, 01:22:01 UTC) saved ETH 2481.74356 and XRP 1.417602
  for 19:00:00 UTC on 9 September, with no `ReportVerified` event. Binance's 60-second averages for that minute: 2482.2830 and 1.41800 (USDT).
- Polymarket's API (`https://gamma-api.polymarket.com/markets?slug=SLUG&closed=true`, field `closedTime`) shows these eight closing at 01:22:39 or 01:22:40 UTC (corrected on 1 January 2027; we first listed five):
  `eth-updown-15m-1788979500`, `eth-updown-15m-1788980400`, `eth-updown-5m-1788980100`, `eth-updown-5m-1788980400`, `xrp-updown-15m-1788979500`, `xrp-updown-15m-1788980400`, `xrp-updown-5m-1788980100`, `xrp-updown-5m-1788980400`.

This is a match in timing. We did not trace the older contracts reading those two values.

## Limits

The script does not decode the signed reports. We did that for all 14,604 transactions, and `report_seconds_late` is one of the results.
The signatures were checked by Chainlink's Verifier contract, not recomputed by us. Volume counts shares, not dollars.

The compilation is CC BY 4.0 and the script is MIT (see `LICENSE.md`).
