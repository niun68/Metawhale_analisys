#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Download internal tx from Blockscout with retries & backoff (503-aware).
"""
import argparse, requests, time, os
import pandas as pd
from scripts.utils import load_env, backoff_sleep

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--address", required=True)
    ap.add_argument("--out", default="internal_tx_blockscout.csv")
    ap.add_argument("--base", default=None, help="Override API base URL")
    ap.add_argument("--max-pages", type=int, default=5000)
    ap.add_argument("--page-size", type=int, default=1000)
    args = ap.parse_args()

    env = load_env()
    base = args.base or env.get("BLOCKSCOUT_BASE", "https://blockscout.com/polygon/mainnet/api")
    addr = args.address

    rows = []
    page = 1
    attempts = 0
    while page <= args.max_pages:
        params = {
            "module": "account",
            "action": "txlistinternal",
            "address": addr,
            "page": page,
            "offset": args.page_size,
            "sort": "asc",
        }
        try:
            r = requests.get(base, params=params, timeout=20)
            if r.status_code != 200:
                raise RuntimeError(f"HTTP {r.status_code}")
            data = r.json()
            if str(data.get("status")) != "1" or not data.get("result"):
                print(f"Page {page}: no more data.")
                break
            rows.extend(data["result"])
            if page % 25 == 0:
                print(f"Downloaded {len(rows)} rows...")
            page += 1
            attempts = 0
            time.sleep(0.15)
        except Exception as e:
            attempts += 1
            print(f"Error on page {page}: {e} (attempt {attempts})")
            if attempts > 5:
                print("Giving up due to repeated errors.")
                break
            backoff_sleep(attempts)

    if rows:
        pd.DataFrame(rows).to_csv(args.out, index=False)
        print("Saved", args.out, "rows:", len(rows))
    else:
        print("No data saved.")

if __name__ == "__main__":
    main()
