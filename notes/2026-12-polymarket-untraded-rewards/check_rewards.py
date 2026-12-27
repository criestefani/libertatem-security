#!/usr/bin/env python3
"""Rebuilds the figures of the note from the CSV files in this folder.

  python3 check_rewards.py                   figures from the files
  python3 check_rewards.py --day 2026-12-24  recounts one UTC day of rewards from UMA's public index
  python3 check_rewards.py --sample 50       draws untraded markets and asks Polymarket's API for their trades

Read-only, standard library only, no key. MIT License.
"""
import argparse
import concurrent.futures as cf
import csv
import datetime as dt
import gzip
import json
import os
import random
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
INDEX = ("https://api.goldsky.com/api/public/project_clus2fndawbcc01w31192938i/subgraphs/"
         "polygon-managed-optimistic-oracle-v2/1.0.5/gn")
GAMMA = "https://gamma-api.polymarket.com/markets?closed=true&id="
TRADES = "https://data-api.polymarket.com/v2/trades?limit=5&condition="
STEP = 1200  # seconds per query
PLAYER = {"soccer_player_goals_plus_assists", "points", "rebounds", "soccer_player_goals", "threes", "assists",
          "soccer_anytime_goalscorer", "steals", "blocks", "soccer_player_shots", "soccer_player_shots_on_target",
          "soccer_player_assists", "soccer_player_goalkeeper_saves",
          "receiving_yards", "receptions", "rushing_yards", "passing_yards", "passing_touchdowns", "longest_reception",
          "anytime_touchdowns", "first_touchdowns", "two_plus_touchdowns"}


def rows(name):
    path = os.path.join(HERE, name)
    with (gzip.open(path, "rt", newline="") if name.endswith(".gz") else open(path, newline="")) as f:
        return list(csv.DictReader(f))


def fetch(url, body=None):
    error = None
    for attempt in range(8):
        try:
            headers = {"user-agent": "check-rewards/1"}
            if body:
                headers["content-type"] = "application/json"
            req = urllib.request.Request(url, json.dumps(body).encode() if body else None, headers)
            with urllib.request.urlopen(req, timeout=40) as r:
                answer = json.load(r)
            if not (body and (answer.get("errors") or not answer.get("data"))):
                return answer
            error = answer
        except Exception as e:  # network errors are retried, never skipped
            error = e
        time.sleep(1.5 * (attempt + 1))
    raise SystemExit(f"no answer from {url[:60]}: {error}")


def figures():
    bands = {b["volume_shares"]: b for b in rows("rewards-by-volume.csv")}
    paid = sum(float(b["rewards_usdc"]) for b in bands.values())
    matched = {k: b for k, b in bands.items() if k != "not matched to a market"}
    base = sum(float(b["rewards_usdc"]) for b in matched.values())
    answers = sum(int(b["answers_paid"]) for b in matched.values())
    volume = sum(int(b["volume_total_shares"]) for b in matched.values())
    print(f"undisputed answers {sum(int(b['answers_paid']) for b in bands.values()):,}, rewards ${paid:,.2f}; "
          f"matched to a market {answers:,}, ${base:,.2f}")
    for k, b in matched.items():
        print(f"  {k}: {int(b['answers_paid']):,} answers ({int(b['answers_paid']) / answers:.1%}), "
              f"${float(b['rewards_usdc']):,.2f} ({float(b['rewards_usdc']) / base:.1%} of rewards), "
              f"{int(b['volume_total_shares']) / volume:.1%} of volume")
    none = float(bands["no trade"]["rewards_usdc"])
    print(f"no trade: {none / base:.1%} of matched rewards, {none / paid:.1%} of all rewards")
    for r in rows("rewards-by-subject.csv"):
        print(f"  {r['fee_type']}: {int(r['answers_paid']):,} answers, no trade {int(r['no_trade_answers']):,}, "
              f"${float(r['no_trade_rewards_usdc']):,.2f}")
    sports = rows("rewards-by-sports-type.csv")
    for name, keep in (("one player", PLAYER), ("exact score", {"soccer_exact_score"}), ("spread", {"spreads"}),
                       ("total", {"totals"}), ("winner", {"moneyline"})):
        s = [r for r in sports if r["sports_market_type"] in keep]
        a, z = sum(int(r["answers_paid"]) for r in s), sum(int(r["no_trade_answers"]) for r in s)
        print(f"  {name}: {a:,} answers, no trade {z / a:.0%}, ${sum(float(r['no_trade_rewards_usdc']) for r in s):,.2f}")
    top = rows("rewards-by-proposer.csv")[0]
    print(f"largest proposer {top['proposer']}: ${float(top['rewards_usdc']):,.2f} ({float(top['rewards_usdc']) / paid:.1%}), "
          f"${float(top['no_trade_rewards_usdc']):,.2f} on markets with no trade")
    listed = rows("no-trade-answers.csv.gz")
    print(f"rows in no-trade-answers.csv.gz: {len(listed):,}, ${sum(float(r['reward_usdc']) for r in listed):,.2f}")


def window(start):
    out, last = [], ""
    while True:
        got = fetch(INDEX, {"query": '{optimisticPriceRequests(first:1000,orderBy:id,where:{proposalTimestamp_gte:%d,'
                            'proposalTimestamp_lt:%d,id_gt:"%s"}){id reward state disputer}}'
                            % (start, start + STEP, last)})["data"]["optimisticPriceRequests"]
        out += [int(r["reward"]) for r in got if r["state"] == "Settled" and not r["disputer"]]
        if len(got) < 1000:
            return out
        last = got[-1]["id"]


def day(name):
    start = int(dt.datetime.strptime(name, "%Y-%m-%d").replace(tzinfo=dt.timezone.utc).timestamp())
    with cf.ThreadPoolExecutor(6) as ex:
        got = [r for part in ex.map(window, range(start, start + 86400, STEP)) for r in part]
    print(f"{name}: {len(got):,} undisputed answers, ${sum(got) / 1e6:,.2f}")
    for r in rows("rewards-daily.csv"):
        if r["day_utc"] == name:
            same = int(r["answers_paid"]) == len(got) and abs(float(r["rewards_usdc"]) - sum(got) / 1e6) < 0.01
            print("same as rewards-daily.csv" if same else f"rewards-daily.csv says {dict(r)}")


def trades(market_id):
    market = fetch(GAMMA + market_id)
    if not market:
        return market_id, None
    return market_id, len(fetch(TRADES + market[0]["conditionId"])["data"])


def sample(n):
    ids = [r["market_id"] for r in random.sample(rows("no-trade-answers.csv.gz"), n)]
    with cf.ThreadPoolExecutor(6) as ex:
        got = list(ex.map(trades, ids))
    print(f"{n} markets drawn: {sum(t == 0 for _, t in got)} with no trade, "
          f"{sum(bool(t) for _, t in got)} with trades {[m for m, t in got if t]}, "
          f"{sum(t is None for _, t in got)} not found")


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("--day", metavar="YYYY-MM-DD", help="recount one UTC day from the public index")
    a.add_argument("--sample", metavar="N", type=int, help="check N untraded markets in Polymarket's API")
    args = a.parse_args()
    day(args.day) if args.day else sample(args.sample) if args.sample else figures()
