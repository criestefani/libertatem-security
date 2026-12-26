#!/usr/bin/env python3
"""Rebuilds the figures of the note from the CSV files in this folder.

  python3 check_windows.py                    figures from the files
  python3 check_windows.py --live 2026-12-24  recounts one UTC day from UMA's public index and compares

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
WINDOWS = (10, 15, 30, 60, 120)
STEP = 1200  # seconds per query


def rows(name):
    with open(os.path.join(HERE, name), newline="") as f:
        return list(csv.DictReader(f))


def query(q):
    error = None
    for attempt in range(8):
        try:
            req = urllib.request.Request(INDEX, json.dumps({"query": q}).encode(),
                                         {"content-type": "application/json", "user-agent": "check-windows/1"})
            with urllib.request.urlopen(req, timeout=40) as r:
                answer = json.load(r)
            if answer.get("data") and not answer.get("errors"):
                return answer["data"]
            error = answer
        except Exception as e:  # network errors are retried, never skipped
            error = e
        time.sleep(1.5 * (attempt + 1))
    raise SystemExit(f"index did not answer: {error}")


def fetch(start):
    out, last = [], ""
    while True:
        got = query('{optimisticPriceRequests(first:1000,orderBy:id,where:{proposalTimestamp_gte:%d,'
                    'proposalTimestamp_lt:%d,id_gt:"%s"}){id proposalTimestamp proposalExpirationTimestamp}}'
                    % (start, start + STEP, last))["optimisticPriceRequests"]
        out += [int(r["proposalExpirationTimestamp"]) - int(r["proposalTimestamp"]) for r in got]
        if len(got) < 1000:
            return out
        last = got[-1]["id"]


def figures():
    days = rows("windows-daily.csv")
    n = sum(int(d["proposals"]) for d in days)
    print(f"proposals {n:,}, {days[0]['day_utc']} to {days[-1]['day_utc']}")
    for w in WINDOWS:
        k = sum(int(d[f"window_{w}m"]) for d in days)
        print(f"  {w:>3} minutes: {k:,} ({k / n:.1%})")
    bands = rows("by-volume.csv")
    markets, volume = sum(int(b["markets"]) for b in bands), sum(int(b["volume"]) for b in bands)
    print(f"markets {markets:,}, volume {volume:,} shares")
    for b in bands:
        m = int(b["markets"])
        fast = m - int(b["window_120m"])
        print(f"  {b['volume_shares']}: {m:,} markets ({m / markets:.1%}), {int(b['volume']) / volume:.1%} of volume, "
              f"under 2 h {fast / m:.1%}, 15 min or less {(int(b['window_10m']) + int(b['window_15m'])) / m:.1%}, "
              f"$250 bond {int(b['bond_250']) / m:.1%}, disputed {int(b['disputed']) / m:.3%}")
    p = rows("proposers-by-volume.csv")
    by_n = sorted(p, key=lambda r: -int(r["answers_that_stood"]))[0]
    total = sum(float(r["volume_shares"]) for r in p)
    print(f"largest proposer {by_n['address']}: {int(by_n['answers_that_stood']) / markets:.1%} of answers, "
          f"{float(by_n['volume_shares']) / total:.1%} of volume; ten largest by volume "
          f"{sum(float(r['volume_shares']) for r in p[:10]) / total:.1%}")
    for t in rows("windows-by-type.csv"):
        print(f"  {t['fee_type']}: {int(t['markets']):,} markets, under 2 h {1 - int(t['window_120m']) / int(t['markets']):.1%}")
    short = [r for r in rows("settled-after-window.csv") if r["window_minutes"] != "120"]
    print(f"undisputed, under 2 h, final within 5 min of the deadline: "
          f"{sum(int(r['within_5m_of_deadline']) for r in short) / sum(int(r['undisputed_settled']) for r in short):.1%}")
    for m in rows("settled-by-month.csv"):
        a = int(m["undisputed_settled"])
        print(f"{m['month']}: settled in under 110 min {int(m['settled_under_110m']) / a:.1%}, "
              f"under 18 min {int(m['settled_under_18m']) / a:.1%}")


def live(day):
    start = int(dt.datetime.strptime(day, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp())
    with cf.ThreadPoolExecutor(6) as ex:
        got = [w for part in ex.map(fetch, range(start, start + 86400, STEP)) for w in part]
    count = collections.Counter(w // 60 for w in got)
    print(f"{day}: {len(got):,} proposals; " + ", ".join(f"{k} min {v:,}" for k, v in sorted(count.items())))
    for r in rows("windows-daily.csv"):
        if r["day_utc"] == day:
            same = int(r["proposals"]) == len(got) and all(int(r[f"window_{w}m"]) == count[w] for w in WINDOWS)
            print("same as windows-daily.csv" if same else f"windows-daily.csv says {dict(r)}")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--live", metavar="YYYY-MM-DD", help="recount one UTC day from the public index")
    args = a.parse_args()
    live(args.live) if args.live else figures()
