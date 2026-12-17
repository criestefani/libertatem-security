// Triage of an EIP-7702 incident from one transaction hash, using only a public RPC.
// Libertatem Security, 17 Dec 2026. MIT licence.
//
//   npm install viem@2
//   node triage.mjs [txHash] [rpcUrl]
//
// Default: the PoolTogether V3 Pods v2 attack on Ethereum (15 Dec 2026).
// Reads only. No keys, no transactions.

import {
  createPublicClient, http, keccak256, toHex, getAddress, sliceHex,
} from 'viem'
import { mainnet } from 'viem/chains'
import { recoverAuthorizationAddress } from 'viem/utils'

const TX = process.argv[2] ?? '0x01c089b5a5f4927e39f47ed2da586a2a9538d2d7435e6cf62b84b902cbcebf35'
const RPC = process.argv[3] ?? 'https://ethereum-rpc.publicnode.com'
const client = createPublicClient({ chain: mainnet, transport: http(RPC) })

const UPGRADED = keccak256(toHex('Upgraded(address)'))
const DELEGATION_PREFIX = '0xef0100'

const tx = await client.getTransaction({ hash: TX })
const block = await client.getBlock({ blockNumber: tx.blockNumber })
const receipt = await client.getTransactionReceipt({ hash: TX })

console.log('tx                 ', tx.hash)
console.log('type               ', tx.type)
console.log('block              ', tx.blockNumber, new Date(Number(block.timestamp) * 1000).toISOString())
console.log('index in block     ', tx.transactionIndex)
console.log('priority fee (wei) ', tx.maxPriorityFeePerGas)
console.log('gas paid by (from) ', tx.from)
console.log('to                 ', tx.to)
console.log('status             ', receipt.status, `(${receipt.logs.length} logs)`)

const auths = tx.authorizationList ?? []
console.log('authorizations     ', auths.length)

for (const [i, a] of auths.entries()) {
  const authority = await recoverAuthorizationAddress({ authorization: a })
  const nonceNow = await client.getTransactionCount({ address: authority })
  const codeNow = await client.getCode({ address: authority })
  const delegatedTo = codeNow && codeNow.startsWith(DELEGATION_PREFIX)
    ? getAddress(sliceHex(codeNow, 3)) : null
  console.log(`\nauthorization #${i}`)
  console.log('  chainId          ', a.chainId)
  console.log('  delegate to      ', getAddress(a.address))
  console.log('  nonce signed for ', a.nonce)
  console.log('  signed by        ', authority)
  console.log('  authority nonce now', nonceNow)
  console.log('  authority code now ', codeNow ?? '0x', delegatedTo ? `(delegated to ${delegatedTo})` : '')

  // The question that decides the triage: did this account have a delegation before the attack?
  // If the authorization was consumed by the attack transaction itself, nothing was visible on chain
  // beforehand: the attacker held a valid signature from that key.
  try {
    const before = tx.blockNumber - 1n
    const nonceBefore = await client.getTransactionCount({ address: authority, blockNumber: before })
    const codeBefore = await client.getCode({ address: authority, blockNumber: before })
    console.log(`  at block ${before}: nonce ${nonceBefore}, code ${codeBefore ?? '0x'}`)
    // How long was the account parked at this nonce? Find the block of its last transaction.
    if (nonceBefore === a.nonce && a.nonce > 0) {
      let lo = 0n, hi = before
      while (lo < hi) {
        const mid = (lo + hi) / 2n
        const n = await client.getTransactionCount({ address: authority, blockNumber: mid })
        if (n >= a.nonce) hi = mid; else lo = mid + 1n
      }
      const last = await client.getBlock({ blockNumber: lo })
      const days = (Number(block.timestamp) - Number(last.timestamp)) / 86400
      console.log(`  nonce reached ${a.nonce} at block ${lo} (${new Date(Number(last.timestamp) * 1000).toISOString()}),`,
        `${days.toFixed(0)} days before the attack: any signature for nonce ${a.nonce} made in that window stayed valid`)
    }
  } catch (e) {
    console.log('  state before the attack: this RPC refuses historical queries; try an archive RPC as the 2nd argument')
  }
}

const upgrades = receipt.logs.filter(l => l.topics[0] === UPGRADED)
console.log(`\nUpgraded(address) events in this tx: ${upgrades.length}`)
for (const l of upgrades) {
  console.log('  proxy', getAddress(l.address), '-> implementation', getAddress(sliceHex(l.topics[1], 12)))
}
