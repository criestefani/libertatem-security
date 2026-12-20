#!/usr/bin/env python3
"""Re-check the Polymarket football corner markets in corner-markets.csv.

For every condition ID in the file, reads:
  - the trades ever recorded, from Polymarket's data API (v2);
  - the payout written on chain, from the ConditionalTokens contract on Polygon.
Then prints totals and any row whose payout differs from the file. Markets that were
open on 20 December 2026 may have resolved since: those are reported separately.

Read-only, Python 3.9+, standard library only, no API key. About 5 minutes for all rows.

  python3 check_corners.py                 # all rows
  python3 check_corners.py --sample 500    # a random sample
"""
import argparse, collections, csv, json, os, random, time, urllib.request

CTF = "4d97dcd97ec945f40cf65f87097ace5ea0476045"          # ConditionalTokens
MULTICALL = "0xcA11bde05977b3631167028862bE2a173976CA11"  # Multicall3
DENOMINATOR, NUMERATORS = "dd34de67", "0504c814"          # payoutDenominator(bytes32), payoutNumerators(bytes32,uint256)
RESULTS = {(2, 1, 1): "50-50", (1, 1, 0): "first", (1, 0, 1): "second", (0, 0, 0): "open"}


def fetch(url, body=None, tries=7):
    headers = {"user-agent": "check-corners/1", "content-type": "application/json"}
    for n in range(tries):
        try:
            data = json.dumps(body).encode() if body else None
            with urllib.request.urlopen(urllib.request.Request(url, data, headers), timeout=60) as r:
                j = json.load(r)
            if body is None or "result" in j:
                return j
            err = j.get("error")
        except Exception as e:  # network errors and rate limits: wait and retry
            err = e
        time.sleep(2 * (n + 1))
    raise RuntimeError(f"{url} failed: {err}")


def word(n):
    return f"{n:064x}"


def multicall(rpc, calls):
    """aggregate3 over ConditionalTokens; returns one integer per call."""
    items, offsets, at = [], [], 32 * len(calls)
    for c in calls:
        padded = c + "0" * ((64 - len(c) % 64) % 64)
        items.append(word(int(CTF, 16)) + word(0) + word(96) + word(len(c) // 2) + padded)
    for i in items:
        offsets.append(word(at))
        at += len(i) // 2
    data = "0x82ad56cb" + word(32) + word(len(items)) + "".join(offsets) + "".join(items)
    out = fetch(rpc, {"jsonrpc": "2.0", "id": 1, "method": "eth_call", "params": [{"to": MULTICALL, "data": data}, "latest"]})["result"][2:]
    values = []
    for i in range(len(calls)):
        p = 128 + 2 * int(out[128 + 64 * i:192 + 64 * i], 16)
        values.append(int(out[p + 192:p + 256], 16))
    return values


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--file", default=os.path.join(here, "corner-markets.csv"))
    ap.add_argument("--sample", type=int, help="check only this many random rows")
    ap.add_argument("--rpc", default="https://polygon-bor-rpc.publicnode.com")
    a = ap.parse_args()
    with open(a.file, newline="", encoding="utf-8") as f:
        rows = {r["condition_id"]: r for r in csv.DictReader(f)}
    ids = sorted(rows)
    if a.sample:
        ids = random.sample(ids, min(a.sample, len(ids)))

    trades = []
    for i in range(0, len(ids), 20):
        j = fetch("https://data-api.polymarket.com/v2/trades?limit=100&condition=" + ",".join(ids[i:i + 20]))
        if j["pagination"]["has_more"]:
            raise RuntimeError("more than 100 trades in one group of 20 markets: lower the group size")
        trades += j["data"]

    chain = {}
    for i in range(0, len(ids), 100):
        part = ids[i:i + 100]
        calls = [s for c in part for s in (DENOMINATOR + c[2:], NUMERATORS + c[2:] + word(0), NUMERATORS + c[2:] + word(1))]
        v = multicall(a.rpc, calls)
        for k, c in enumerate(part):
            chain[c] = RESULTS.get(tuple(v[3 * k:3 * k + 3]), "other")

    print(f"markets checked: {len(ids)}")
    print(f"trades: {len(trades)} in {len({t['condition_id'] for t in trades})} markets, "
          f"{sum(t['size'] for t in trades):.2f} contracts, ${sum(t['size'] * t['price'] for t in trades):.2f} paid")
    print("payout on chain now:", dict(collections.Counter(chain.values())))
    since = [c for c in ids if rows[c]["result"] == "open" and chain[c] != "open"]
    differ = [c for c in ids if rows[c]["result"] != "open" and chain[c] != rows[c]["result"]]
    print(f"resolved since the file was made: {len(since)}; different from the file: {len(differ)}")
    for c in differ:
        print("  ", c, "file:", rows[c]["result"], "chain:", chain[c])


if __name__ == "__main__":
    main()
