#!/usr/bin/env python3
"""Rebuild the tables of the note from rule-splits.csv. Standard library only."""
import csv
from collections import Counter
from pathlib import Path

rows = list(csv.DictReader(open(Path(__file__).with_name("rule-splits.csv"), encoding="utf-8")))
first = Counter(r["category_rater_1"] for r in rows)
second = Counter(r["category_rater_2"] for r in rows)
agree = sum(r["category_rater_1"] == r["category_rater_2"] for r in rows)
repeated = Counter(r["category_rater_1"] for r in rows if r["seen_in_more_than_one_market"] == "yes")

n = len(rows)
chance = sum(first[c] * second[c] for c in first) / n**2
kappa = (agree / n - chance) / (1 - chance)

print(f"{'category':<20}{'rater 1':>8}{'rater 2':>8}{'repeated':>9}")
for cat, count in first.most_common():
    print(f"{cat:<20}{count:>8}{second[cat]:>8}{repeated[cat]:>9}")
print(f"{'total':<20}{n:>8}{sum(second.values()):>8}{sum(repeated.values()):>9}")
print(f"\nSame category from both raters: {agree} of {n} (Cohen's kappa {kappa:.2f})")
