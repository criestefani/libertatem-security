#!/usr/bin/env python3
"""Rebuilds the figures of the note from proposers.csv, daily.csv and api-samples.csv.

  python3 check_proposers.py                    figures from the files
  python3 check_proposers.py --live 2026-12-24  recounts one UTC day from UMA's public index and compares

Read-only, standard library only, no key. A live day takes about 5 to 30 seconds. MIT License.
"""
import argparse
import collections
import concurrent.futures as cf
import csv
import datetime as dt
import json
import os
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = ("https://api.goldsky.com/api/public/project_clus2fndawbcc01w31192938i/subgraphs/"
         "polygon-managed-optimistic-oracle-v2/1.0.5/gn")
STEP = 1200  # seconds per window


def rows(name):
    with open(os.path.join(HERE, name), newline="") as f:
        return list(csv.DictReader(f))


def query(q):
    error = None
    for attempt in range(8):
        try:
            req = urllib.request.Request(INDEX, json.dumps({"query": q}).encode(),
                                         {"content-type": "application/json", "user-agent": "check-proposers/1"})
            with urllib.request.urlopen(req, timeout=40) as r:
                answer = json.load(r)
            if answer.get("data") and not answer.get("errors"):
                return answer["data"]
            error = answer
        except Exception as e:  # network errors are retried, never skipped
            error = e
        time.sleep(1.5 * (attempt + 1))
    raise SystemExit(f"index did not answer: {error}")


def window(start):
    out, last = [], ""
    while True:
        got = query('{optimisticPriceRequests(first:1000,orderBy:id,where:{proposalTimestamp_gte:%d,'
                    'proposalTimestamp_lt:%d,id_gt:"%s"}){id proposer}}' % (start, start + STEP, last)
                    )["optimisticPriceRequests"]
        out += got
        if len(got) < 1000:
            return out
        last = got[-1]["id"]


def figures():
    p = [dict(r, n=int(r["proposals"]), bad=int(r["overturned"]), disp=int(r["disputed"]),
              rew=float(r["rewards_usdc"])) for r in rows("proposers.csv")]
    p.sort(key=lambda r: -r["n"])
    total, active = sum(r["n"] for r in p), [r for r in p if r["n"]]
    listed = [r for r in p if r["on_list_2026_12_25"] == "True"]
    print(f"proposals {total:,} by {len(active)} addresses; rewards ${sum(r['rew'] for r in p):,.0f}")
    for k in (1, 3, 5, 10, 37, 50):
        print(f"  top {k}: {sum(r['n'] for r in p[:k]) / total:.1%}")
    print(f"on the list {len(listed)}; proposed {sum(r['n'] > 0 for r in listed)}; "
          f"never the proposer {sum(r['n'] == 0 for r in listed)}")
    print(f"addresses with 1,000 or more: {sum(r['n'] >= 1000 for r in p)}; "
          f"median {sorted(r['n'] for r in active)[len(active) // 2]}")
    for name, g in (("largest", p[:1]), ("all others", p[1:]), ("total", p)):
        n, bad = sum(r["n"] for r in g), sum(r["bad"] for r in g)
        print(f"{name}: disputed {sum(r['disp'] for r in g):,}, overturned {bad:,}, 1 in {n / bad:,.0f}")
    owner = p[0]["shared_owner"]
    print(f"addresses sharing the largest one's owner: {sum(r['n'] for r in p if r['shared_owner'] == owner) / total:.1%}")
    months = collections.defaultdict(lambda: [0, 0, 0])
    days = rows("daily.csv")
    for r in days:
        m = months[r["day_utc"][:7]]
        m[0] += 1
        m[1] += int(r["largest_address"])
        m[2] += int(r["proposals"])
    for k, (d, a, n) in sorted(months.items()):
        print(f"{k}: largest {a / d:,.0f} a day, everyone else {(n - a) / d:,.0f} a day, share {a / n:.1%}")
    act = [int(r["proposers"]) for r in days]
    print(f"active per day: {min(act)} to {max(act)}; daily total matches: {sum(int(r['proposals']) for r in days) == total}")
    for r in rows("api-samples.csv"):
        print(f"{r['week_utc']}: {int(r['through_api_contract']) / int(r['sampled']):.1%} through the API contract")


def live(day):
    start = int(dt.datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp())
    with cf.ThreadPoolExecutor(6) as ex:
        got = [r for w in ex.map(window, range(start, start + 86400, STEP)) for r in w]
    count = collections.Counter(r["proposer"] for r in got)
    top, n = count.most_common(1)[0]
    print(f"{day}: {len(got):,} proposals by {len(count)} addresses; largest {top} with {n:,} ({n / len(got):.1%})")
    for r in rows("daily.csv"):
        if r["day_utc"] == day:
            same = int(r["proposals"]) == len(got) and int(r["proposers"]) == len(count)
            print("same as daily.csv" if same else f"daily.csv says {r['proposals']} by {r['proposers']}")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--live", metavar="YYYY-MM-DD", help="recount one UTC day from the public index")
    args = a.parse_args()
    live(args.live) if args.live else figures()
