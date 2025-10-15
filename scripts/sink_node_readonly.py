#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Read-only checks against the T&S proxy/implementation via minimal ABI.

Usage:
  python sink_node_readonly.py --proxy 0x1CaeF...3a63 --abi minimal_abi.json [--rpc URL]
"""
import argparse, json, os
from web3 import Web3
from scripts.utils import to_checksum, read_json, write_json, load_env

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--proxy", required=True, help="Proxy address (checksummed)")
    ap.add_argument("--abi", default="minimal_abi.json", help="Path to minimal ABI JSON")
    ap.add_argument("--rpc", default=None, help="RPC URL (default from .env POLYGON_RPC or public)")
    ap.add_argument("--out", default="out_readonly", help="Output folder")
    args = ap.parse_args()

    env = load_env()
    rpc = args.rpc or env.get("POLYGON_RPC", "https://polygon-rpc.com")
    w3 = Web3(Web3.HTTPProvider(rpc))

    proxy = to_checksum(args.proxy)
    abi = read_json(args.abi)
    c = w3.eth.contract(address=proxy, abi=abi)

    result = {}
    try:
        result["owner"] = c.functions.owner().call()
    except Exception as e:
        result["owner_error"] = str(e)
    try:
        result["paused"] = c.functions.paused().call()
    except Exception as e:
        result["paused_error"] = str(e)
    for fn in ("signer","payments"):
        try:
            result[fn] = getattr(c.functions, fn)().call()
        except Exception as e:
            result[f"{fn}_error"] = str(e)

    print(json.dumps(result, indent=2))
    os.makedirs(args.out, exist_ok=True)
    write_json(result, os.path.join(args.out, "readonly_report.json"))

if __name__ == "__main__":
    main()
