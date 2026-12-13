#!/usr/bin/env python3
"""Rebuild every number in the note from the CSV files in data/.

Python 3.9+, standard library only. Run from this folder:

    python3 rebuild_table.py

Nothing here touches the network. To re-collect the dispute events from the chain,
see fetch_disputes.py.
"""
import csv
import math
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"

LEGACY = "0xee3afe347d5c74317041e2618c49534daf887c24"   # UMA OptimisticOracleV2
MANAGED = "0x2c0367a9db231ddebd88a94b4f6461a6e47c58b1"  # UMA ManagedOptimisticOracleV2 (ERC1967 proxy)
REPORTER = "0x53703dd6129d723066b6362510e5ae2fecd48218"  # PolymarketOOReporter (proxy)
WINDOW_FROM, WINDOW_TO = 80_944_963, 98_944_963          # 18,000,000 Polygon blocks
WINDOW_START_UTC = datetime(2025, 12, 29, 11, 52, 49, tzinfo=timezone.utc)  # timestamp of block 80,944,963
WINDOW_END_UTC = datetime(2026, 12, 13, 0, 49, 20, tzinfo=timezone.utc)    # timestamp of block 98,944,963
CATEGORIES = ["Sports", "Other", "Geopolitics", "Politics", "Crypto", "Tech/Space"]


def read(name):
    with open(DATA / name, newline="") as f:
        return list(csv.DictReader(f))


def pct(a, b):
    return f"{100 * a / b:.1f}%" if b else "n/a"


def wilson(k, n, z=1.96):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def when(s):
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def table(header, rows):
    widths = [max(len(str(x)) for x in col) for col in zip(header, *rows)]
    line = lambda r: "| " + " | ".join(str(x).ljust(w) for x, w in zip(r, widths)) + " |"
    print(line(header))
    print("|" + "|".join("-" * (w + 2) for w in widths) + "|")
    for r in rows:
        print(line(r))
    print()


def main():
    events = read("dispute-events.csv")
    pairs = read("flip-pairs.csv")
    assert all(WINDOW_FROM <= int(e["block"]) <= WINDOW_TO for e in events)

    # 1. Where the disputes are recorded
    by_oracle = Counter(e["oracle"] for e in events)
    legacy = [e for e in events if e["oracle"] == LEGACY]
    print(f"## 1. DisputePrice events, blocks {WINDOW_FROM:,}-{WINDOW_TO:,} "
          f"({WINDOW_START_UTC:%Y-%m-%d %H:%M} to {WINDOW_END_UTC:%Y-%m-%d %H:%M} UTC)\n")
    table(["Oracle", "Address", "DisputePrice events", "Share"], [
        ["UMA OptimisticOracleV2 (legacy)", LEGACY, by_oracle[LEGACY], pct(by_oracle[LEGACY], len(events))],
        ["UMA ManagedOptimisticOracleV2", MANAGED, by_oracle[MANAGED], pct(by_oracle[MANAGED], len(events))],
        ["Total", "", len(events), "100.0%"],
    ])
    print(f"Last DisputePrice on the legacy oracle: block {int(legacy[-1]['block']):,} at {legacy[-1]['time_utc']}\n")

    # 2. By month
    months = defaultdict(lambda: [0, 0, 0])
    for e in events:
        m = months[e["time_utc"][:7]]
        m[0 if e["oracle"] == LEGACY else 1] += 1
        m[2] += e["requester"] == REPORTER
    print("## 2. By month (UTC; first and last month are partial)\n")
    table(["Month", "Legacy OOv2", "Managed OOv2", "Managed share", "of which PolymarketOOReporter"],
          [[k, a, b, pct(b, a + b), c] for k, (a, b, c) in sorted(months.items())])
    since_march = [v for k, v in months.items() if k >= "2026-03"]
    a, b = sum(v[0] for v in since_march), sum(v[1] for v in since_march)
    print(f"March 2026 to window end: legacy {a}, managed {b}, managed share {pct(b, a + b)}\n")

    # 3. The new requester in the last 30 and 7 days of the window
    print("## 3. PolymarketOOReporter share of DisputePrice events\n")
    rep = [e for e in events if e["requester"] == REPORTER]
    print(f"First reporter dispute: {rep[0]['time_utc']} (block {int(rep[0]['block']):,}); "
          f"all {len(rep)} on {'the managed oracle' if all(e['oracle'] == MANAGED for e in rep) else 'mixed oracles'}")
    rows = []
    for days in (30, 7):
        cut = WINDOW_END_UTC - timedelta(days=days)
        w = [e for e in events if when(e["time_utc"]) >= cut]
        k = sum(e["requester"] == REPORTER for e in w)
        rows.append([f"last {days} days (from {cut:%Y-%m-%d %H:%M} UTC)", len(w), k, pct(k, len(w)),
                     sum(e["oracle"] == LEGACY for e in w)])
    print()
    table(["Window", "DisputePrice events", "by PolymarketOOReporter", "Share", "on legacy oracle"], rows)

    # 4. Reversal ("flip") rate, legacy-only vs both oracles
    def rates(rs):
        out = defaultdict(lambda: [0, 0])
        for r in rs:
            if r["status"] in ("flipped", "confirmed"):      # split (0.5) and unknown are excluded
                for key in (r["category"], "All"):
                    out[key][1] += 1
                    out[key][0] += r["status"] == "flipped"
        return out
    before = rates([p for p in pairs if p["oracle"] == LEGACY])
    after = rates(pairs)
    print("## 4. Reversal rate of disputed proposals (flipped / (flipped + confirmed))\n")
    rows = []
    for cat in ["All"] + CATEGORIES:
        fb, nb = before[cat]
        fa, na = after[cat]
        rows.append([cat, f"{fb}/{nb}", pct(fb, nb), f"{fa}/{na}", pct(fa, na)])
    table(["Category", "Legacy only", "Rate", "Both oracles", "Rate"], rows)
    with open(DATA / "reversal-by-category.csv", "w", newline="") as f:   # derived file, rewritten each run
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["category", "legacy_only_reversed", "legacy_only_resolved", "legacy_only_rate_pct",
                    "both_oracles_reversed", "both_oracles_resolved", "both_oracles_rate_pct"])
        for cat in ["All"] + CATEGORIES:
            (fb, nb), (fa, na) = before[cat], after[cat]
            w.writerow([cat, fb, nb, f"{100 * fb / nb:.1f}", fa, na, f"{100 * fa / na:.1f}"])
    fa, na = after["All"]
    lo, hi = wilson(fa, na)
    print(f"Both oracles, 95% Wilson interval: {lo:.1f}% to {hi:.1f}%")
    st = Counter(p["status"] for p in pairs)
    print(f"Pairs: {len(pairs)} (flipped {st['flipped']}, confirmed {st['confirmed']}, "
          f"split {st['split']}, unknown {st['unknown']}); "
          f"by path {dict(Counter(p['resolution_path'] for p in pairs))}\n")

    # 5. Disputed questions of the last 30 days, state at 2026-12-13 19:04 UTC
    snap = read("disputed-questions-30d-2026-12-13.csv")
    print("## 5. Questions with a dispute in the 30 days to 2026-12-13 19:04 UTC\n")
    states = Counter((q["final_answer_onchain"], q["latest_request_state"] or "-") for q in snap)
    table(["Final answer on-chain", "Last disputed request state", "Questions"],
          [[a, b, n] for (a, b), n in sorted(states.items(), key=lambda x: -x[1])])
    adapter = [q for q in snap if q["resolution_path"] == "adapter"]
    esc = Counter(q["escalation"] for q in adapter)
    print(f"Total {len(snap)}; CTF-adapter questions {len(adapter)}: last cycle a first dispute {esc['first-dispute']}, "
          f"a second dispute (decided by the UMA vote) {esc['second-dispute']}")


if __name__ == "__main__":
    main()
