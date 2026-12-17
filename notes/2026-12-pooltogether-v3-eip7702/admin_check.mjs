// Who can upgrade this proxy, and is that key asleep or delegated?
// Libertatem Security, 17 Dec 2026. MIT licence.
//
//   npm install viem@2
//   node admin_check.mjs <proxyAddress> [rpcUrl] [blockNumber]
//
// Reads the EIP-1967 admin slot, the admin's owner() if it is a ProxyAdmin, and for the account at the
// end of that chain: is it a plain key, a contract, or a key delegated with EIP-7702; its nonce; and the
// date of its last transaction (needs an archive RPC; https://eth.drpc.org answered without a key on
// 17 Dec 2026). Read-only. Run it on your own contracts.

import { createPublicClient, http, getAddress, sliceHex } from 'viem'
import { mainnet } from 'viem/chains'

const [proxy, rpc = 'https://eth.drpc.org', blockArg] = process.argv.slice(2)
if (!proxy) { console.error('usage: node admin_check.mjs <proxyAddress> [rpcUrl] [blockNumber]'); process.exit(2) }
const client = createPublicClient({ chain: mainnet, transport: http(rpc) })
const at = blockArg ? BigInt(blockArg) : await client.getBlockNumber()

const ADMIN_SLOT = '0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103'
const OWNER_ABI = [{ type: 'function', name: 'owner', stateMutability: 'view', inputs: [], outputs: [{ type: 'address' }] }]

async function describe (address) {
  const code = await client.getCode({ address, blockNumber: at })
  if (!code || code === '0x') return { kind: 'key (EOA)' }
  if (code.startsWith('0xef0100')) return { kind: `key delegated by EIP-7702 to ${getAddress(sliceHex(code, 3))}` }
  return { kind: 'contract' }
}

async function lastTx (address) {
  const nonce = await client.getTransactionCount({ address, blockNumber: at })
  if (nonce === 0) return { nonce, last: 'never sent a transaction' }
  let lo = 0n, hi = at
  while (lo < hi) {
    const mid = (lo + hi) / 2n
    const n = await client.getTransactionCount({ address, blockNumber: mid })
    if (n >= nonce) hi = mid; else lo = mid + 1n
  }
  const [b, head] = await Promise.all([client.getBlock({ blockNumber: lo }), client.getBlock({ blockNumber: at })])
  const days = Math.round((Number(head.timestamp) - Number(b.timestamp)) / 86400)
  return { nonce, last: `${new Date(Number(b.timestamp) * 1000).toISOString()} (block ${lo}, ${days} days before block ${at})` }
}

const slot = await client.getStorageAt({ address: proxy, slot: ADMIN_SLOT, blockNumber: at })
const admin = getAddress(sliceHex(slot, 12))
console.log('block          ', at)
console.log('proxy          ', getAddress(proxy))
console.log('admin (1967)   ', admin, (await describe(admin)).kind)

let holder = admin
try {
  const owner = await client.readContract({ address: admin, abi: OWNER_ABI, functionName: 'owner', blockNumber: at })
  console.log('admin.owner()  ', owner)
  holder = owner
} catch { /* the admin is not an Ownable ProxyAdmin */ }

const d = await describe(holder)
console.log('upgrade key    ', holder, d.kind)
if (!d.kind.startsWith('contract')) {
  try {
    const t = await lastTx(holder)
    console.log('nonce          ', t.nonce)
    console.log('last tx        ', t.last)
  } catch {
    console.log('last tx         this RPC refuses historical queries; pass an archive RPC')
  }
}
