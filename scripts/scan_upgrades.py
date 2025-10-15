#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Scan Upgraded/AdminChanged/BeaconUpgraded events via topics and block chunking.
"""
import argparse
from web3 import Web3
from eth_utils import keccak
from scripts.utils import load_env

def topic(sig: str) -> str:
    return "0x"+keccak(text=sig).hex()

EVENTS = {
    "Upgraded": topic("Upgraded(address)"),
    "AdminChanged": topic("AdminChanged(address,address)"),
    "BeaconUpgraded": topic("BeaconUpgraded(address)"),
}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--proxy", required=True)
    ap.add_argument("--start", type=int, default=0)
    ap.add_argument("--end", default="latest")
    ap.add_argument("--chunk", type=int, default=5000)
    ap.add_argument("--rpc", default=None)
    args = ap.parse_args()

    env = load_env()
    rpc = args.rpc or env.get("POLYGON_RPC", "https://polygon-rpc.com")
    w3 = Web3(Web3.HTTPProvider(rpc))

    to_block = w3.eth.block_number if args.end == "latest" else int(args.end)
    start = int(args.start)
    chunk = int(args.chunk)
    proxy = Web3.to_checksum_address(args.proxy)

    for name, t0 in EVENTS.items():
        print(f"== Scanning {name} ==")
        cur = start
        found = 0
        while cur <= to_block:
            end = min(to_block, cur + chunk - 1)
            try:
                logs = w3.eth.get_logs({
                    "fromBlock": cur,
                    "toBlock": end,
                    "address": proxy,
                    "topics": [t0],
                })
                if logs:
                    found += len(logs)
                    for lg in logs:
                        print(name, "block", lg["blockNumber"], "tx", lg["transactionHash"].hex())
            except Exception as e:
                print(f"Error {cur}-{end}:", e)
            cur = end + 1
        print(f"-- {name} total:", found)

if __name__ == "__main__":
    main()
