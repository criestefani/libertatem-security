# 34 market rules with two readings, from 12 prediction market platforms

Data and script behind the Libertatem Research note
[Five ways a market rule gives two answers: 34 cases from 12 prediction market platforms](https://libertatem.pro/research/market-rules-two-answers/)
(22 December 2026).

From 13 to 21 December 2026 we sent 12 platforms a private review of some of their open markets. This folder lists the
34 numbered cases in those reviews, without platform names, market names or quotes. The order is random.

| Type | The fix has to | Rater 1 | Rater 2 |
|---|---|---|---|
| `two_texts` | make two texts say the same thing | 10 | 12 |
| `undefined_term` | define the word that decides | 9 | 9 |
| `source_or_measure` | name one source, one figure, one reading time | 8 | 6 |
| `dates` | set or move a deadline or resolution date | 4 | 4 |
| `no_outcome` | say what happens in a case the rule skips | 3 | 3 |

The two raters gave the same type to 31 of 34 cases (Cohen's kappa 0.88). Both are AI agents; the second worked from the
original reviews without seeing the first result.

## Files

| File | What it is |
|---|---|
| `rule-splits.csv` | One row per case: `case`, `category_rater_1`, `category_rater_2`, `seen_in_more_than_one_market`, `pattern` (one line describing the problem). |
| `count_splits.py` | Rebuilds the counts and the agreement from the file. Standard library only. |

```
python3 count_splits.py
```

## Limits

This is not a sample. We chose the platforms and the markets, and usually stopped at three cases per platform, so the
counts describe our list and not how common each problem is. No platform had replied when we published.

The compilation is CC BY 4.0 and the script is MIT (see `LICENSE.md`).
