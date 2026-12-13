#!/usr/bin/env python3
"""Re-collect data/dispute-events.csv from Polygon: every UMA DisputePrice on both oracles.

Python 3.9+, standard library only, public RPC, no API key. About 180 eth_getLogs calls;
takes a few minutes. Usage (from this folder):

    python3 fetch_disputes.py                      # the note's window, writes dispute-events.fetched.csv
    python3 fetch_disputes.py FROM_BLOCK TO_BLOCK  # any other window
    diff <(sort data/dispute-events.csv) <(sort dispute-events.fetched.csv)

question_id is keccak256(ancillaryData): the questionID the Polymarket CTF adapters use.
Proposer and disputer addresses are deliberately not written out.
"""
import csv
import json
import sys
import time
import urllib.request
from datetime import datetime, timezone

RPCS = ["https://polygon.drpc.org", "https://polygon.gateway.tenderly.co"]
ORACLES = ["0xee3afe347d5c74317041e2618c49534daf887c24",   # UMA OptimisticOracleV2 (legacy)
           "0x2c0367a9db231ddebd88a94b4f6461a6e47c58b1"]   # UMA ManagedOptimisticOracleV2
# keccak256("DisputePrice(address,address,address,bytes32,uint256,bytes,int256)")
DISPUTE_PRICE = "0x5165909c3d1c01c5d1e121ac6f6d01dda1ba24bc9e1f975b5a375339c15be7f3"
CHUNK = 100_000

# --- minimal Keccak-256 (Ethereum flavour), so no dependency is needed -------------------------
_RC = [0x0000000000000001, 0x0000000000008082, 0x800000000000808A, 0x8000000080008000,
       0x000000000000808B, 0x0000000080000001, 0x8000000080008081, 0x8000000000008009,
       0x000000000000008A, 0x0000000000000088, 0x0000000080008009, 0x000000008000000A,
       0x000000008000808B, 0x800000000000008B, 0x8000000000008089, 0x8000000000008003,
       0x8000000000008002, 0x8000000000000080, 0x000000000000800A, 0x800000008000000A,
       0x8000000080008081, 0x8000000000008080, 0x0000000080000001, 0x8000000080008008]
_ROT = [[0, 36, 3, 41, 18], [1, 44, 10, 45, 2], [62, 6, 43, 15, 61], [28, 55, 25, 21, 56], [27, 20, 39, 8, 14]]
_M = (1 << 64) - 1


def _rol(x, n):
    return ((x << n) | (x >> (64 - n))) & _M if n else x


def keccak256(data: bytes) -> bytes:
    rate = 136
    p = bytearray(data) + b"\x01"
    p += b"\x00" * (-len(p) % rate)
    p[-1] |= 0x80
    a = [[0] * 5 for _ in range(5)]
    for off in range(0, len(p), rate):
        for i in range(rate // 8):
            a[i % 5][i // 5] ^= int.from_bytes(p[off + 8 * i:off + 8 * i + 8], "little")
        for rc in _RC:
            c = [a[x][0] ^ a[x][1] ^ a[x][2] ^ a[x][3] ^ a[x][4] for x in range(5)]
            d = [c[(x - 1) % 5] ^ _rol(c[(x + 1) % 5], 1) for x in range(5)]
            a = [[a[x][y] ^ d[x] for y in range(5)] for x in range(5)]
            b = [[0] * 5 for _ in range(5)]
            for x in range(5):
                for y in range(5):
                    b[y][(2 * x + 3 * y) % 5] = _rol(a[x][y], _ROT[x][y])
            a = [[b[x][y] ^ ((~b[(x + 1) % 5][y]) & b[(x + 2) % 5][y]) for y in range(5)] for x in range(5)]
            a[0][0] ^= rc
    return b"".join(a[i % 5][i // 5].to_bytes(8, "little") for i in range(4))


assert keccak256(b"DisputePrice(address,address,address,bytes32,uint256,bytes,int256)").hex() == DISPUTE_PRICE[2:]

# --- RPC ----------------------------------------------------------------------------------------
_calls = 0


def rpc(method, params):
    global _calls
    err = None
    for attempt in range(8):
        url = RPCS[(_calls + attempt) % len(RPCS)]
        body = json.dumps({"jsonrpc": "2.0", "id": 1, "method": method, "params": params}).encode()
        req = urllib.request.Request(url, body, {"content-type": "application/json", "user-agent": "dispute-scan/1"})
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                out = json.load(r)
            if "error" in out:
                raise RuntimeError(out["error"])
            _calls += 1
            return out["result"]
        except Exception as e:  # rotate provider and back off
            err = e
            time.sleep(1 + attempt)
    raise RuntimeError(f"{method} failed: {err}")


def get_logs(lo, hi):
    try:
        return rpc("eth_getLogs", [{"fromBlock": hex(lo), "toBlock": hex(hi), "address": ORACLES, "topics": [DISPUTE_PRICE]}])
    except RuntimeError:
        if hi - lo < 1000:
            raise
        mid = (lo + hi) // 2
        return get_logs(lo, mid) + get_logs(mid + 1, hi)


def block_time(log):
    if log.get("blockTimestamp"):
        return int(log["blockTimestamp"], 16)
    return int(rpc("eth_getBlockByNumber", [log["blockNumber"], False])["timestamp"], 16)


def main():
    lo = int(sys.argv[1]) if len(sys.argv) > 1 else 80_944_963
    hi = int(sys.argv[2]) if len(sys.argv) > 2 else 98_944_963
    out = []
    for start in range(lo, hi + 1, CHUNK):
        end = min(hi, start + CHUNK - 1)
        for log in get_logs(start, end):
            d = bytes.fromhex(log["data"][2:])
            off = int.from_bytes(d[64:96], "big")
            n = int.from_bytes(d[off:off + 32], "big")
            ancillary = d[off + 32:off + 32 + n]
            out.append([int(log["blockNumber"], 16),
                        datetime.fromtimestamp(block_time(log), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                        log["address"].lower(), "0x" + log["topics"][1][-40:], log["transactionHash"],
                        int(log["logIndex"], 16), "0x" + keccak256(ancillary).hex(),
                        d[0:32].rstrip(b"\x00").decode(), int.from_bytes(d[96:128], "big", signed=True)])
        print(f"{start:,}-{end:,}: {len(out)} events so far", file=sys.stderr)
    out.sort(key=lambda r: (r[0], r[5]))
    with open("dispute-events.fetched.csv", "w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["block", "time_utc", "oracle", "requester", "tx_hash", "log_index", "question_id", "identifier", "proposed_price"])
        w.writerows(out)
    print(f"wrote dispute-events.fetched.csv ({len(out)} events)", file=sys.stderr)


if __name__ == "__main__":
    main()
