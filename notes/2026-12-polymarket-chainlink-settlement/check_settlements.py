#!/usr/bin/env python3
"""Check the figures in "117,150 Polymarket markets settled on a Chainlink price" (Libertatem Research, 31 December 2026).

  python3 check_settlements.py            recompute the counts from the CSV files in this folder
  python3 check_settlements.py --live 10  also check 10 random markets against a public Polygon node

Read-only. Python 3.8+, standard library, no API key. MIT licence.
"""
import csv, gzip, json, os, random, sys, time, urllib.request
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
RPC = os.environ.get("POLYGON_RPC", "https://polygon-bor-rpc.publicnode.com")
MODULE = "0xc12ec12e0000326890ca5560def5eb5c22b16814"      # Polymarket ChainlinkReporterModule
DATASTORE = "0xe3c5ac146f205d84f770b4cbe647be6eb7d0c4ce"   # Polymarket DataStore
VERIFIER = "0x2e6621e5e3f916d5e512124dd79e06b55e258054"    # Chainlink Verifier 2.0.0
REPORTED = "0xdc53ded0d26e27b31f5cf0e3d4c9c4bbf186d45abf6b5f88af0b1534bfbe677f"  # RequestReported
WRITTEN = "0xace7fbeae43cbce3303f11cbedb1726ae9eb2931a60d43a3e3ea067db55c05c1"   # ValueWrittenWithMetadata
VERIFIED = "0x58ca9502e98a536e06e72d680fcc251e5d10b72291a281665a2c2dc0ac30fcc5"  # ReportVerified


def rows(name):
    path = os.path.join(HERE, name)
    f = gzip.open(path, "rt", encoding="utf-8") if name.endswith(".gz") else open(path, encoding="utf-8")
    with f:
        return list(csv.DictReader(f))


def rpc(method, params):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    for attempt in range(5):
        try:
            req = urllib.request.Request(RPC, body, {"content-type": "application/json", "user-agent": "check/1"})
            reply = json.load(urllib.request.urlopen(req, timeout=20))
            if reply.get("result") is not None:
                return reply["result"]
            error = reply
        except Exception as exc:
            error = exc
        time.sleep(1 + attempt)
    raise SystemExit(f"node error: {error}")


def word(data, i):
    return int(data[2 + 64 * i:66 + 64 * i], 16)


def side(start, end):
    return "Up" if end >= start else "Down"


def recount(s, p):
    price = {(x["asset"], int(x["time_unix"])): x for x in p}
    print("prices saved:", len(p), "| distinct asset and time:", len(price), "| transactions:", len({x["tx"] for x in p}))
    print("reports stamped late:", dict(Counter(x["report_seconds_late"] for x in p if x["report_seconds_late"] != "0")))
    used, match, rule, late, late_close, small, ties, ties_up = set(), 0, 0, 0, 0, 0, 0, 0
    for x in s:
        a, t0 = x["asset"], int(x["start_unix"])
        t1 = t0 + int(x["duration_seconds"])
        b, e = int(x["start_price_e18"]), int(x["end_price_e18"])
        k0, k1 = (a, t0), (a, t1)
        used |= {k0, k1}
        match += int(price[k0]["price_e18"]) == b and int(price[k1]["price_e18"]) == e
        rule += side(b, e) == x["paid"]
        close = abs(e - b) * 10000 < b
        is_late = "0" != price[k0]["report_seconds_late"] or "0" != price[k1]["report_seconds_late"]
        late, late_close = late + is_late, late_close + (is_late and close)
        small += close
        ties += b == e
        ties_up += b == e and x["paid"] == "Up"
    print(f"markets: {len(s)} | use the saved prices: {match} | paid by the rule: {rule} | distinct prices used: {len(used)}")
    print(f"markets touched by a late report: {late}, of which moved under 0.01%: {late_close}")
    print(f"moved under 0.01%: {small} ({100 * small / len(s):.1f}%) | exact ties: {ties}, paid Up: {ties_up}")
    v = [(x["asset"].split("_")[0], float(x["volume_shares"])) for x in s if x["volume_shares"]]
    total = sum(n for _, n in v)
    print(f"in Polymarket's API: {len(v)} | shares: {total:,.0f} | BTC: {100 * sum(n for a, n in v if a == 'BTC') / total:.0f}% | no trades: {sum(n == 0 for _, n in v)}")
    n, bad = Counter(), Counter()
    for x in rows("binance-sample.csv"):
        b, e = int(x["chainlink_start_e18"]), int(x["chainlink_end_e18"])
        m = abs(e - b) / b * 100
        k = "under 0.01%" if m < .01 else "0.01% to 0.02%" if m < .02 else "over 0.02%"
        n[k] += 1
        bad[k] += side(float(x["binance_start_avg60"]), float(x["binance_end_avg60"])) != x["paid"]
    print("Binance sample (markets, disagree):", {k: (n[k], bad[k]) for k in n})


def live(s, p, count):
    price = {(x["asset"], int(x["time_unix"])): x for x in p}
    good = 0
    for x in random.sample(s, count):
        t0 = int(x["start_unix"])
        logs = rpc("eth_getLogs", [{"address": MODULE, "topics": [REPORTED, x["request_id"]],
                                    "fromBlock": hex(int(x["settled_block"])), "toBlock": hex(int(x["settled_block"]))}])
        d = logs[0]["data"]
        ok = [word(d, 0) == int(x["start_price_e18"]), word(d, 1) == int(x["end_price_e18"]), (word(d, 2) > 0) == (x["paid"] == "Up")]
        for t in (t0, t0 + int(x["duration_seconds"])):
            q = price[(x["asset"], t)]
            receipt = rpc("eth_getTransactionReceipt", [q["tx"]])["logs"]
            ok.append(any(l["address"].lower() == VERIFIER and l["topics"][:2] == [VERIFIED, q["feed_id"]] for l in receipt))
            ok.append(any(l["address"].lower() == DATASTORE and l["topics"][0] == WRITTEN and l["topics"][3] == q["feed_id"]
                          and word(l["data"], 0) == int(q["price_e18"]) and word(l["data"], 3) == t for l in receipt))
        good += all(ok)
        print("ok " if all(ok) else "DIFFERENT", x["asset"], x["duration_seconds"], "s from", time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime(t0)), x["paid"], x["request_id"][:36])
    print(f"{good} of {count} match the chain")


if __name__ == "__main__":
    s, p = rows("settlements.csv.gz"), rows("prices.csv.gz")
    recount(s, p)
    if "--live" in sys.argv:
        live(s, p, int(sys.argv[sys.argv.index("--live") + 1]))
