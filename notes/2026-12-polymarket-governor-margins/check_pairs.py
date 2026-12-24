#!/usr/bin/env python3
"""Rebuild the tables of the note from the two CSV files, and optionally re-read the markets from Polymarket's public API.

  python3 check_pairs.py          # tables from the files, offline
  python3 check_pairs.py --live   # also re-read the 12 events of the six states, and compare the rule texts (no key)

Standard library only. MIT.
"""
import argparse, collections, csv, datetime as dt, json, os, statistics, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
API = "https://gamma-api.polymarket.com/events?slug="


def read(name):
    with open(os.path.join(HERE, name), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def when(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc) if s else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--live", action="store_true")
    a = ap.parse_args()
    ev, qs = read("margin-events.csv"), read("six-states-questions.csv")
    by = collections.defaultdict(dict)
    for r in ev:
        by[r["state"]][r["race"]] = r
    pairs = {s: p for s, p in by.items() if len(p) == 2}
    paid = {s: p for s, p in pairs.items() if p["governor"]["last_paid_utc"] and p["senate"]["last_paid_utc"]}
    gap = {s: abs((when(p["governor"]["last_paid_utc"]) - when(p["senate"]["last_paid_utc"])).total_seconds()) / 3600
           for s, p in paid.items()}
    print(f"events {len(ev)}, fully paid {sum(bool(r['last_paid_utc']) for r in ev)}, "
          f"states with both races {len(pairs)}, both paid {len(paid)}")
    print(f"hours between the two, both paid: median {statistics.median(gap.values()):.2f}, "
          f"under one hour {sum(g < 1 for g in gap.values())}, longest {max(gap.values()):.1f} ({max(gap, key=gap.get)})")
    print("\nGovernor open, Senate paid")
    for s, p in sorted(pairs.items()):
        if s in paid:
            continue
        key = s.lower().replace(" ", "-")
        o = [q for q in qs if q["state"] == key and q["race"] == "governor" and q["paid_onchain"] == "no"]
        print(f"  {s:<14} Senate paid {p['senate']['last_paid_utc'][:10]}  open questions {len(o):>2}  "
              f"with a proposal {sum(bool(q['proposer']) for q in o)}  traded ${sum(float(q['volume_usd']) for q in o):>9,.0f}")
    o = [q for q in qs if q["race"] == "governor" and q["paid_onchain"] == "no"]
    print(f"  total: {len(o)} open, {sum(q['tradable'] == 'yes' for q in o)} tradable, "
          f"${sum(float(q['volume_usd']) for q in o):,.0f} traded, unclaimed rewards ${sum(int(q['reward_usd']) for q in o):,}")
    if not a.live:
        return
    print("\nLive")
    for s in sorted(set(pairs) - set(paid)):
        text = {}
        for race in ("governor", "senate"):
            req = urllib.request.Request(API + pairs[s][race]["event_slug"], headers={"user-agent": "check-pairs/1"})
            with urllib.request.urlopen(req, timeout=30) as resp:
                e = json.load(resp)[0]
            text[race] = e["markets"][0]["description"].replace("gubernatorial", "Senate")
            n = [m for m in e["markets"] if not m["closed"]]
            print(f"  {s:<14} {race:<9} open {len(n):>2}, with a proposal {sum(bool(m.get('umaResolutionStatus')) for m in n)}")
        print(f"  {s:<14} rules equal except the office: {text['governor'] == text['senate']}")


if __name__ == "__main__":
    main()
