#!/usr/bin/env python3
"""Check the figures in "One account writes the price" (Libertatem Research, 30 December 2026).

  python3 check_void_prices.py            recompute the counts from void-prices.csv and config-sample.csv
  python3 check_void_prices.py --live 20  also re-read 20 random rows from a public Polygon node

Read-only. Python 3.8+, standard library, no API key. MIT licence.
"""
import csv, json, os, random, statistics as st, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
RPC = os.environ.get("POLYGON_RPC", "https://polygon-bor-rpc.publicnode.com")
AGGREGATOR = "0x0A0a0A0A8B00C51b7D810501b03F230028C04a87"
WRITER = "0x8c7c1a80d8347cc6315dbe8f1271a5ad8c5ea73c"
DEAD = "0x000000000000000000000000000000000000dead"
PRICE_WRITTEN = "0x28d9936491238f37d4312477e785d5a8741084dafe0999a54f396a29144c6dc0"  # OOReporterP3ResultReported
PROPOSED = "0xb8e19bf6c02c74c20cfc00567a3be20e29f089d4ed11da6726011dbbcd2ee787"       # OutcomeProposed
SEL_CONFIG, SEL_DISPUTERS = "0x3ebd01a5", "0xf0396262"  # requestConfigs(bytes29), getDisputerModules(bytes29)


def rows(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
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


def words(data):
    data = data[2:]
    return [int(data[i:i + 64], 16) for i in range(0, len(data), 64)]


def recount():
    r = rows("void-prices.csv")
    price = lambda x: float(x["price_written_first_outcome"])
    wait = [int(x["seconds_price_to_final"]) for x in r]
    print("prices written:", len(r))
    for rule in ("equal_split", "lfmp", ""):
        g = [x for x in r if x["fallback_rule"] == rule]
        print(f"  rule {rule or '(market not in API)'}: {len(g)}, at 0.5: {sum(price(x) == .5 for x in g)}, other: {sum(price(x) != .5 for x in g)}, "
              f"traded: {sum(int(x['volume_shares'] or 0) > 0 for x in g)}, shares: {sum(int(x['volume_shares'] or 0) for x in g):,}")
    print("other than 0.5, all rules:", sum(price(x) != .5 for x in r))
    print(f"price to final: min {min(wait)} s, median {st.median(wait) / 60:.1f} min, within 6 min {sum(w <= 360 for w in wait)}, max {max(wait) / 60:.0f} min")
    g = [x for x in r if x["fallback_rule"] == "lfmp" and x["last_trade_before_uma_answer"] and int(x["volume_shares"]) >= 1000]
    d = [abs(price(x) - float(x["last_trade_before_uma_answer"])) for x in g]
    print(f"lfmp, 1,000+ shares: {len(g)}, median gap to last trade {st.median(d):.3f}, within 5 cents {sum(v <= .0501 for v in d)}, over 10 cents {sum(v > .1001 for v in d)}")
    s = rows("config-sample.csv")
    print(f"config sample: {len(s)}, only disputer is 0x...dEaD: {sum(x['disputers'].lower() == DEAD for x in s)}, finalizer is the writer: {sum(x['finalizer'].lower() == WRITER for x in s)}")


def live(n):
    bad = 0
    for x in random.sample(rows("void-prices.csv"), n):
        rid = x["request_id"]
        event = rid[:60] + "0" * 6
        logs = [l for l in rpc("eth_getTransactionReceipt", [x["price_tx"]])["logs"] if len(l["topics"]) > 1 and l["topics"][1] == rid]
        writer = ["0x" + l["topics"][2][-40:] for l in logs if l["topics"][0] == PRICE_WRITTEN]
        value = [words(l["data"])[3] / 1e6 for l in logs if l["topics"][0] == PROPOSED]
        cfg = words(rpc("eth_call", [{"to": AGGREGATOR, "data": SEL_CONFIG + event[2:]}, "latest"]))
        dis = words(rpc("eth_call", [{"to": AGGREGATOR, "data": SEL_DISPUTERS + event[2:]}, "latest"]))
        ok = (writer == [WRITER] and value == [float(x["price_written_first_outcome"])] and cfg[3] == 300
              and cfg[7] == int(WRITER, 16) and dis[1:] == [1, int(DEAD, 16)])
        bad += not ok
        print("ok " if ok else "DIFFERENT", value, x["question"][:70])
    print(f"{n - bad} of {n} match")


if __name__ == "__main__":
    recount()
    if "--live" in sys.argv:
        i = sys.argv.index("--live")
        live(int(sys.argv[i + 1]) if len(sys.argv) > i + 1 else 20)
