# Libertatem Security

Independent security reviews for teams that hold other people's money on-chain.

Every finding we report comes with a test that runs and proves the impact. No severity inflation, no findings you have to take on faith.

**Website:** https://libertatem.pro

## What we review

- **Smart contracts.** DeFi protocols, exchanges, wallets, brokers and betting platforms. Each issue is delivered with a runnable proof of concept and a suggested fix.
- **Prediction market resolution.** The rules a market resolves by, and the process that resolves it: ambiguous wording, edge cases the rules do not cover, and how much it would cost to contest or manipulate an outcome.

## What this repository is for

The public material behind our research notes: datasets and tests you can run yourself. If we publish a number, the data and the method to reproduce it belong here.

## Research notes

| Date | Note | Data and scripts |
|---|---|---|
| 2027-01-01 | [One missing minute of prices held 32 Polymarket markets for about six hours. We timed 634,838 markets to see how often that happens](https://libertatem.pro/research/polymarket-late-settlement/) | [notes/2027-01-polymarket-late-settlement](notes/2027-01-polymarket-late-settlement) |
| 2026-12-31 | [117,150 Polymarket markets settled on a Chainlink price in a month. We compared every price with Chainlink’s signed reports, and all match](https://libertatem.pro/research/polymarket-chainlink-settlement/) | [notes/2026-12-polymarket-chainlink-settlement](notes/2026-12-polymarket-chainlink-settlement) |
| 2026-12-30 | [When a game is called off, one account writes Polymarket’s payout price. The only address set to dispute it is a dead one](https://libertatem.pro/research/polymarket-void-price/) | [notes/2026-12-polymarket-void-price](notes/2026-12-polymarket-void-price) |
| 2026-12-29 | [980 addresses with Polymarket’s name are on public blocklists. Four in five are on only one of three](https://libertatem.pro/research/blocklists-polymarket-lookalikes/) | [notes/2026-12-polymarket-lookalike-lists](notes/2026-12-polymarket-lookalike-lists) |
| 2026-12-28 | [In 76 competitions, Polymarket’s new contracts came with a shorter dispute clock: 30 minutes, not two hours](https://libertatem.pro/research/polymarket-v2-dispute-clock/) | [notes/2026-12-polymarket-v2-dispute-clock](notes/2026-12-polymarket-v2-dispute-clock) |
| 2026-12-27 | [In December, about half of the rewards for answering Polymarket’s questions went to markets nobody traded](https://libertatem.pro/research/polymarket-untraded-rewards/) | [notes/2026-12-polymarket-untraded-rewards](notes/2026-12-polymarket-untraded-rewards) |
| 2026-12-26 | [Two hours to dispute, says the help page. In December, two thirds of Polymarket’s answers had less](https://libertatem.pro/research/polymarket-challenge-window/) | [notes/2026-12-polymarket-challenge-window](notes/2026-12-polymarket-challenge-window) |
| 2026-12-25 | [361 addresses can answer for Polymarket. One of them gives 44% of the answers](https://libertatem.pro/research/polymarket-proposer-concentration/) | [notes/2026-12-polymarket-proposer-concentration](notes/2026-12-polymarket-proposer-concentration) |
| 2026-12-24 | [The legislature counts last: six governor markets are still open, but Vermont’s paid in nine days](https://libertatem.pro/research/polymarket-governor-margins/) | [notes/2026-12-polymarket-governor-margins](notes/2026-12-polymarket-governor-margins) |
| 2026-12-23 | [Past the end date doesn’t mean late: 3,278 Polymarket markets with no proposed answer](https://libertatem.pro/research/polymarket-past-end-date/) | [notes/2026-12-polymarket-past-end-date](notes/2026-12-polymarket-past-end-date) |
| 2026-12-22 | [Five ways a market rule gives two answers: 34 cases from 12 prediction market platforms](https://libertatem.pro/research/market-rules-two-answers/) | [notes/2026-12-market-rule-splits](notes/2026-12-market-rule-splits) |
| 2026-12-20 | [13,104 corner markets, five trades and a three-month wait for 50-50](https://libertatem.pro/research/polymarket-corner-markets/) | [notes/2026-12-polymarket-corner-markets](notes/2026-12-polymarket-corner-markets) |
| 2026-12-19 | [33,049 rule notices, 29,041 edits: what Polymarket clarifies after a market is created](https://libertatem.pro/research/polymarket-rule-notices/) | [notes/2026-12-polymarket-rule-notices](notes/2026-12-polymarket-rule-notices) |
| 2026-12-17 | [PoolTogether V3: the EIP-7702 delegation arrived inside the attack transaction, from a key idle for 2,268 days](https://libertatem.pro/research/pooltogether-v3-eip7702-authorization/) | [notes/2026-12-pooltogether-v3-eip7702](notes/2026-12-pooltogether-v3-eip7702) |
| 2026-12-13 | [Polymarket's disputes moved to UMA's managed oracle: 27.4% of disputed proposals are reversed, not 12.1%](https://libertatem.pro/research/polymarket-disputes-moved-oracles/) | [notes/2026-12-polymarket-disputes-moved-oracles](notes/2026-12-polymarket-disputes-moved-oracles) |

## License

Data files are released under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/); scripts under the MIT License. See [LICENSE.md](LICENSE.md). If you use the data, cite the note it belongs to.

## Responsible disclosure

Findings go to the affected team first, privately. We do not publish details of an unpatched issue, and disclosure is never conditional on payment.

## Contact

- Email: security@libertatem.pro
- PGP key: https://libertatem.pro/pgp.txt
- Fingerprint: `A1BE 2301 3551 CB8C F406 1DF3 44A4 7F1D BB62 E9D6`

For anything sensitive, please encrypt.
