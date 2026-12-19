#!/usr/bin/env python3
"""Count rule notices and rule edits posted on chain for Polymarket questions.

Polymarket posts rule clarifications as AncillaryDataUpdated events on its UMA adapter
contracts (Polygon). One edit can be posted many times, so this script reports both:
  notices  = events
  edits    = distinct (adapter, question, text) triples

Read-only, Python 3.9+, standard library only, no API key.

  python3 count_notices.py --from-block 98888568 --to-block 98890399
  python3 count_notices.py --from-block 98888568 --to-block 98890399 --out notices.ndjson
"""
import argparse, collections, concurrent.futures as cf, json, sys, time, urllib.request

ADAPTERS = [
    "0x65070be91477460d8a7aeeb94ef92fe056c2f2a7",
    "0x69c47de9d4d3dad79590d61b9e05918e03775f24",
    "0x2f5e3684cb1f318ec51b00edba38d79ac2c0aa9d",
    "0x157ce2d672854c848c9b79c49a8cc6cc89176a49",
]
TOPIC = "0x0059e11815211969c0c4aaf3f498b52b6c2f2d14f286275d0862d70de22a836b"  # AncillaryDataUpdated(bytes32 indexed questionID, address indexed owner, bytes update)


def rpc(url, method, params, tries=6):
    body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
    for n in range(tries):
        try:
            req = urllib.request.Request(url, body, {"content-type": "application/json", "user-agent": "count-notices/1"})
            with urllib.request.urlopen(req, timeout=40) as r:
                j = json.load(r)
            if "result" in j:
                return j["result"]
            err = j.get("error")
        except Exception as e:  # network errors and rate limits: wait and retry
            err = e
        time.sleep(1.5 * (n + 1))
    raise RuntimeError(f"{method} failed: {err}")


def text_of(data):
    raw = bytes.fromhex(data[2:])
    size = int.from_bytes(raw[32:64], "big")
    return raw[64:64 + size].decode("utf-8", "replace").strip()


def logs(url, a, b):
    """Fetch [a, b]; split the range when the node refuses it. Never skips a range silently."""
    try:
        return rpc(url, "eth_getLogs", [{"address": ADAPTERS, "topics": [TOPIC], "fromBlock": hex(a), "toBlock": hex(b)}], 4)
    except RuntimeError:
        if a == b:
            raise
        m = (a + b) // 2
        return logs(url, a, m) + logs(url, m + 1, b)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from-block", type=int, required=True)
    ap.add_argument("--to-block", type=int, required=True)
    ap.add_argument("--rpc", default="https://polygon-bor-rpc.publicnode.com")
    ap.add_argument("--step", type=int, default=100, help="blocks per request; public nodes reject wide ranges")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--out", help="write one JSON line per notice")
    a = ap.parse_args()
    spans = [(s, min(s + a.step - 1, a.to_block)) for s in range(a.from_block, a.to_block + 1, a.step)]
    rows = []
    with cf.ThreadPoolExecutor(a.workers) as ex:
        for i, part in enumerate(ex.map(lambda s: logs(a.rpc, *s), spans), 1):
            for l in part:
                rows.append({"block": int(l["blockNumber"], 16), "tx": l["transactionHash"], "logIndex": int(l["logIndex"], 16),
                             "adapter": l["address"].lower(), "question": l["topics"][1], "text": text_of(l["data"])})
            if i % 50 == 0:
                print(f"{i}/{len(spans)} ranges, {len(rows)} notices", file=sys.stderr, flush=True)
    rows.sort(key=lambda r: (r["block"], r["logIndex"]))
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            for r in rows:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
    edits = {(r["adapter"], r["question"], r["text"]) for r in rows}
    questions = {(r["adapter"], r["question"]) for r in rows}
    print(f"blocks {a.from_block}-{a.to_block}: {len(rows)} notices, {len(edits)} edits, {len(questions)} questions")
    per = collections.Counter(r["text"] for r in rows)
    for text, n in per.most_common(5):
        q = len({(r["adapter"], r["question"]) for r in rows if r["text"] == text})
        print(f"  {n:6} notices  {q:6} questions  {text[:110]!r}")


if __name__ == "__main__":
    main()
