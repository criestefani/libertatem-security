# PoolTogether V3: the EIP-7702 delegation arrived inside the attack transaction

Scripts behind the Libertatem Research note
[PoolTogether V3: the EIP-7702 delegation arrived inside the attack transaction, from a key idle for 2,268 days](https://libertatem.pro/research/pooltogether-v3-eip7702-authorization/)
(17 December 2026).

## The finding

On 15 December 2026 an attacker upgraded the two legacy PoolTogether V3 Pods (USDC and DAI) to Multicall3 and then
spent the users' old approvals to them. Read from the chain:

| Field | Value |
|---|---|
| Attack transaction | `0x01c089b5a5f4927e39f47ed2da586a2a9538d2d7435e6cf62b84b902cbcebf35`, block 26,635,842, 15 Dec 2026 12:55:59 UTC, index 0, priority fee 0, type 4 |
| Authorization list | 1 entry: chain 1, delegate `0xcA11bde05977b3631167028862bE2a173976CA11` (Multicall3), nonce 121 |
| Recovered signer | `0x567fb0238d73fcF4DB40C3BD83433b9a39284CaE` (old deployer) |
| Signer one block before | nonce 121, no code; `owner()` of ProxyAdmin `0xE8309a662C45CEaF5e9f52610B87A03d3A3C4C24` |
| Signer's last transaction | block 10,959,181, 29 Sep 2020 19:20:38 UTC (2,268 days before the attack) |
| `Upgraded` events in the attack tx | Pods `0x6F5587E191C8b222F634C78111F97c4851663ba4` and `0x9F4C5D8d9BE360DF36E67F52aE55C1B137B4d0C4`, both to Multicall3 |

The authorization was for the nonce the deployer already had and was consumed by the attack transaction itself, so
the delegation did not exist on chain before the attack. The attacker held a valid signature from an idle key that
still controlled the upgrade path. That is a compromised key, not a standing misconfiguration that other accounts
could share.

## Files

| File | What it does |
|---|---|
| `triage.mjs` | Given a transaction hash: type, authorization list, recovered signers, each signer's nonce and code now and one block before, how long the signer sat at the signed nonce, and the `Upgraded` events in the transaction. |
| `admin_check.mjs` | Given a proxy address (and optionally a block): EIP-1967 admin, the admin's `owner()`, whether the account at the end is a key, a contract or a 7702-delegated key, its nonce, and the date of its last transaction. |

```
npm install viem@2
node triage.mjs 0x01c089b5a5f4927e39f47ed2da586a2a9538d2d7435e6cf62b84b902cbcebf35 https://eth.drpc.org
node admin_check.mjs 0x6F5587E191C8b222F634C78111F97c4851663ba4 https://eth.drpc.org 26635841
```

Both scripts only read from the chain: no keys, no transactions. Historical state needs an archive RPC;
`https://eth.drpc.org` answered without a key on 17 December 2026, `ethereum-rpc.publicnode.com` did not.

## Sources we did not produce

- Revoke.cash, <https://revoke.cash/exploits/pooltogether>: about US$165k stolen; 142,388 USDC from 55 wallets and
  14,655 DAI from 441 wallets between 14:47 and 14:52 UTC; about 1,460 approvals still active.
- DeFiLlama hacks list (`https://api.llama.fi/hacks`): "PoolTogether V3", US$157,000, Access Control.

## Licence

Scripts: MIT, see `LICENSE.md` at the repository root.

Libertatem Security · security@libertatem.pro · https://libertatem.pro
