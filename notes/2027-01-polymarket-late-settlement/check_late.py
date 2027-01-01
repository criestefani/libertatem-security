#!/usr/bin/env python3
"""Check the figures in "One missing minute of prices held 32 Polymarket markets for about six hours" (Libertatem Research, 1 January 2027).

  python3 check_late.py            recompute the counts from the CSV files in this folder
  python3 check_late.py --live 10  also check 10 random late markets against Polymarket's API and a public Polygon node

Read-only. Python 3.8+, standard library, no API key. MIT licence.
"""
import csv, datetime, json, os, random, sys, time, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
RPC = os.environ.get("POLYGON_RPC", "https://polygon.gateway.tenderly.co")
CTF = "0x4D97DCd97eC945f40cF65F87097ACe5EA0476045"  # Conditional Tokens, used by the older contracts
RESOLVED = "0xb44d84d3289691f71497564b85d4233648d9dbae8cbdbb4329f301c3a0185894"  # ConditionResolution
T19 = 1788980400  # 9 September 2026, 19:00 UTC
MISSED = {T19 + 300, T19 + 600, T19 + 900}


def rows(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fetch(url, body=None):
    for attempt in range(5):
        try:
            head = {"user-agent": "check/1", "content-type": "application/json"}
            return json.load(urllib.request.urlopen(urllib.request.Request(url, body, head), timeout=30))
        except Exception as exc:
            error = exc
            time.sleep(1 + attempt)
    raise SystemExit(f"network error: {error}")


def span(group):
    late = sorted(int(r["seconds_late"]) for r in group)
    return f"{len(late)} markets, {late[0] / 60:.1f} to {late[-1] / 60:.1f} min late, median {late[len(late) // 2] / 60:.1f}"


daily, late, sept = rows("daily.csv"), rows("late-markets.csv"), rows("september-9.csv")
total = sum(int(d["markets"]) for d in daily)
print("markets:", total, "| days:", len(daily), "| days with one over 5 min:", sum(int(d["over_5min"]) > 0 for d in daily))
for limit in (120, 300, 1800, 3600, 18000):
    hit = [r for r in late if int(r["seconds_late"]) > limit]
    print(f"over {limit // 60} min: {len(hit)} ({100 * len(hit) / total:.3f}%), older contracts {sum(r['new_contracts'] == '0' for r in hit)}")
assert len(late) == sum(int(d["over_2min"]) for d in daily)

print("\n9 September, 19:00 UTC, to 10 September, 01:15 UTC")
window = [r for r in sept if T19 <= int(r["end_unix"]) <= T19 + 22500]
need19 = [r for r in window if str(T19) in (r["start_unix"], r["end_unix"])]
need_late = [r for r in window if r not in need19 and MISSED & {int(r["start_unix"]), int(r["end_unix"])}]
rest = [r for r in window if r not in need19 and r not in need_late]
print("all:", len(window), "| over 5 min:", sum(int(r["seconds_late"]) > 300 for r in window))
print("needed the 19:00 price:", span(need19))
print("needed a 19:05, 19:10 or 19:15 price:", span(need_late))
print("needed neither:", span(rest))
print("collateral in the 32:", round(sum(float(r["collateral_held_usd"]) for r in need19)), "| shares traded:", round(sum(float(r["volume_shares"]) for r in need19)))
full = [r for r in sept if r["start_price_saved_unix"] and r["end_price_saved_unix"]]
after = [int(r["settled_unix"]) - max(int(r["start_price_saved_unix"]), int(r["end_price_saved_unix"])) for r in full]
print("both prices in our window:", len(full), "| settled before the second price was saved:", sum(a < 0 for a in after), "| quickest:", min(after), "s")
gap = [int(r["settled_unix"]) - max(int(r["start_price_saved_unix"]), int(r["end_price_saved_unix"])) for r in need19]
print("the 32 settled", min(gap), "to", max(gap), "s after their last price")

if "--live" in sys.argv:
    n = int(sys.argv[sys.argv.index("--live") + 1])
    good = 0
    picks = random.sample([r for r in late if r["new_contracts"] == "0"], n)
    for r in picks:
        api = fetch(f"https://gamma-api.polymarket.com/markets?closed=true&slug={r['slug']}")[0]
        closed = int(datetime.datetime.fromisoformat(api["closedTime"].replace("+00", "+00:00")).timestamp())
        query = {"address": CTF, "topics": [RESOLVED, r["condition_id"]], "fromBlock": hex(88000000), "toBlock": "latest"}
        reply = fetch(RPC, json.dumps({"jsonrpc": "2.0", "id": 1, "method": "eth_getLogs", "params": [query]}).encode())
        log = (reply.get("result") or [None])[0]
        block = int(log["blockTimestamp"], 16) if log and log.get("blockTimestamp") else None
        ok = closed == int(r["settled_unix"]) and block is not None and abs(block - closed) <= 5
        good += ok
        print("ok " if ok else "BAD", r["slug"], r["seconds_late"], "s late, block time minus API time:", None if block is None else block - closed)
    print(f"{good} of {n} match")
