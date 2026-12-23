#!/usr/bin/env python3
"""Rebuild the tables of the note from past-end-date.csv, and optionally compare a sample with Polymarket's public API.

  python3 check_overdue.py              # tables from the file, offline
  python3 check_overdue.py --live 200   # also re-read 200 random markets (read-only, no key)

Standard library only. MIT.
"""
import argparse, collections, csv, datetime as dt, json, os, random, re, urllib.parse, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
API = "https://gamma-api.polymarket.com/markets?"
MONTHS = "January February March April May June July August September October November December".split()


def latest_date(text):
    found = []
    for m, d, y in re.findall(r"\b(" + "|".join(MONTHS) + r")\s+(\d{1,2})(?:st|nd|rd|th)?,?\s+(20\d\d)", text or ""):
        try:
            found.append(dt.date(int(y), MONTHS.index(m) + 1, int(d)))
        except ValueError:
            pass
    return str(max(found)) if found else ""


def table(rows, key):
    g = collections.defaultdict(list)
    for r in rows:
        g[r[key]].append(float(r["volume_usd"]))
    for k, v in sorted(g.items(), key=lambda x: -sum(x[1])):
        print(f"  {k:<22}{len(v):>6} markets  ${sum(v):>14,.0f}  traded at all: {sum(x > 0 for x in v)}")
    print(f"  {'total':<22}{len(rows):>6} markets  ${sum(float(r['volume_usd']) for r in rows):>14,.0f}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", type=int, default=0, metavar="N")
    a = ap.parse_args()
    with open(os.path.join(HERE, "past-end-date.csv"), encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    print("All markets, by oracle state"); table(rows, "state")
    none = [r for r in rows if r["state"] == "no_proposal"]
    print("\nNo proposal, by reason still open"); table(none, "group")
    print("\nEnd date earlier than creation:", sum(r["end_date_utc"] < r["created_utc"] for r in none))
    if not a.live:
        return
    sample = {r["condition_id"]: r for r in random.sample(none, min(a.live, len(none)))}
    ids, live = list(sample), {}
    for i in range(0, len(ids), 25):
        for closed in ("false", "true"):
            q = urllib.parse.urlencode([("condition_ids", c) for c in ids[i:i + 25]] + [("limit", 100), ("closed", closed)])
            req = urllib.request.Request(API + q, headers={"user-agent": "check-overdue/1"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                live.update({m["conditionId"]: m for m in json.load(resp)})
    c = collections.Counter()
    for k, r in sample.items():
        m = live.get(k)
        if not m:
            c["not returned"] += 1
            continue
        c["closed since" if m["closed"] else "still open"] += 1
        c["end date " + ("same" if m["endDate"][:19] == r["end_date_utc"][:19] else "changed")] += 1
        c["latest date in rules " + ("same" if latest_date(m["description"]) == r["latest_date_in_rules"] else "changed")] += 1
    print(f"\nLive check of {len(sample)}:", dict(c))


if __name__ == "__main__":
    main()
