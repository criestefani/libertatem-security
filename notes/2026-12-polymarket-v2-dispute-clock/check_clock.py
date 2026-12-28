#!/usr/bin/env python3
"""Rebuilds the figures of the note from the CSV files in this folder.

  python3 check_clock.py          figures from the files
  python3 check_clock.py --live   re-reads the 1,000 answers of sample.csv from UMA's public index and compares

Read-only, standard library only, no key. The live check takes a few seconds. MIT License.
"""
import argparse
import collections
import csv
import json
import os
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = ("https://api.goldsky.com/api/public/project_clus2fndawbcc01w31192938i/subgraphs/"
         "polygon-managed-optimistic-oracle-v2/1.0.5/gn")
NEW = "0x53703dd6129d723066b6362510e5ae2fecd48218"
WINDOWS = (10, 15, 30, 60, 120)


def rows(name):
    with open(os.path.join(HERE, name), newline="") as f:
        return list(csv.DictReader(f))


def query(q):
    error = None
    for attempt in range(6):
        try:
            req = urllib.request.Request(INDEX, json.dumps({"query": q}).encode(),
                                         {"content-type": "application/json", "user-agent": "check-clock/1"})
            with urllib.request.urlopen(req, timeout=40) as r:
                answer = json.load(r)
            if answer.get("data") and not answer.get("errors"):
                return answer["data"]
            error = answer
        except Exception as e:  # network errors are retried, never skipped
            error = e
        time.sleep(1.5 * (attempt + 1))
    raise SystemExit(f"index did not answer: {error}")


def figures():
    comp = rows("competitions.csv")
    moves = collections.Counter((int(c["most_common_before_min"]), int(c["most_common_after_min"])) for c in comp)
    print(f"{len(comp)} competitions; most common clock before -> after:")
    for (a, b), n in moves.most_common():
        print(f"  {a:>3} -> {b:>3} min: {n}")
    print(f"  shorter {sum(n for (a, b), n in moves.items() if b < a)}, same {sum(n for (a, b), n in moves.items() if a == b)}, "
          f"longer {sum(n for (a, b), n in moves.items() if b > a)}")
    days = rows("switched-by-request-day.csv")
    print(f"first request with 30 minutes: {min(d['request_day_utc'] for d in days if int(d['new_contracts_30m']))}")
    for m in rows("windows-by-month.csv"):
        n = sum(int(m[f"window_{w}m"]) for w in WINDOWS)
        line = (f"{m['month']} {m['set']}: {n:,} answers, under 2 h {1 - int(m['window_120m']) / n:.1%}, "
                f"15 min or less {(int(m['window_10m']) + int(m['window_15m'])) / n:.1%}")
        if m["nba"]:
            line += f", NBA {int(m['nba']) / n:.1%}"
        if m["switched_30m"] and int(m["switched_30m"]):
            k = int(m["switched_30m"])
            line += f"; switched answers at 30 min {k:,} ({k / n:.1%}), under 2 h without them {1 - (int(m['window_120m']) + k) / n:.1%}"
        print(line)
    disputes = rows("disputes.csv")
    for c in ("old", "new"):
        mine = [d for d in disputes if d["contracts"] == c]
        print(f"disputes on {c} contracts: {len(mine)}, first answer stood in {sum(d['outcome'] == 'stood' for d in mine)}")
        for outcome in ("different result", "too early"):
            got = [d for d in mine if d["outcome"] == outcome]
            late = [d for d in got if float(d["minutes_from_answer_to_dispute"]) > 30]
            first = {}
            for d in got:
                first[d["match"]] = min(first.get(d["match"], 1e9), float(d["minutes_from_answer_to_dispute"]))
            print(f"  {outcome}: {len(got)}, after minute 30 {len(late)} ({sum(int(d['volume_shares']) for d in late):,} shares); "
                  f"matches {len(first)}, no dispute by minute 30 in {sum(v > 30 for v in first.values())}")
    for t in rows("time-to-final.csv"):
        if t["window_minutes"] == "15":
            print(f"{t['month']}, 15-minute clock: final within 5 min of the deadline "
                  f"{int(t['final_within_5m_of_deadline']) / int(t['undisputed_settled']):.1%}")


def live():
    want = {r["request_id"]: r for r in rows("sample.csv")}
    ids, same, wrong = list(want), 0, []
    for i in range(0, len(ids), 200):
        got = query('{optimisticPriceRequests(first:1000,where:{id_in:["%s"]}){id requester proposalTimestamp '
                    'proposalExpirationTimestamp}}' % '","'.join(ids[i:i + 200]))["optimisticPriceRequests"]
        for g in got:
            r = want.pop(g["id"])
            minutes = (int(g["proposalExpirationTimestamp"]) - int(g["proposalTimestamp"])) // 60
            contracts = "new" if g["requester"].lower() == NEW else "old"
            if minutes == int(r["window_minutes"]) and contracts == r["contracts"]:
                same += 1
            else:
                wrong.append((g["id"], minutes, contracts))
    print(f"same as sample.csv: {same}; different: {len(wrong)}; not found: {len(want)}")
    for w in wrong[:20]:
        print(" ", w)


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--live", action="store_true", help="re-read sample.csv from the public index")
    live() if a.parse_args().live else figures()
