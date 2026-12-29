# Addresses with Polymarket's name on public blocklists

Data and script behind the Libertatem Research note
[980 addresses with Polymarket’s name are on public blocklists. Four in five are on only one of three](https://libertatem.pro/research/blocklists-polymarket-lookalikes/) (29 December 2026).

Lists read: [MetaMask/eth-phishing-detect](https://github.com/MetaMask/eth-phishing-detect) (`src/config.json`),
[phishdestroy/destroylist](https://github.com/phishdestroy/destroylist) (`list.json`) and
[scamsniffer/scam-database](https://github.com/scamsniffer/scam-database) (`blacklist/domains.json`). The credit for the lists is theirs; none of their entries are copied here.

## Files

| File | What it is |
|---|---|
| `check_lists.py` | Downloads the lists and counts the addresses that contain a name. `--dns` asks public DNS which still answer; `--history` rebuilds what MetaMask's list used to hold; `--name` changes the brand. Standard library only, no key. It never contacts the listed sites. |
| `snapshots.csv` | The dates and commits we read, with the size of each list and how many entries contain "polymarket" and "kalshi". |
| `new-by-month.csv` | Names with "polymarket" seen for the first time in our copies of MetaMask's list, by month. |

```
python3 check_lists.py --dns
python3 check_lists.py --dns --history     # downloads about 280 MB, takes about two minutes
```

## Limits

An address on a list was reported by someone; we did not verify each one. An address that answers in DNS may be harmless, parked, for sale or taken down by its host.
The lists change many times a day, so today's counts will differ from those of 29 December 2026.
destroylist removed its versions from late July to early October 2026 from its history, so `snapshots.csv` has a gap there.
`--show` prints names with the dots written as `[.]`. Don't visit them.

The CSV files are CC BY 4.0 and the script is MIT (see `LICENSE.md`).
