#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Optional: download tx via Covalent (requires API key).
"""
import argparse, os, requests, pandas as pd

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--address", required=True)
    ap.add_argument("--chain", type=int, default=137)
    ap.add_argument("--key", default=None)
    ap.add_argument("--out", default="covalent_export.csv")
    args = ap.parse_args()

    key = args.key or os.environ.get("COVALENT_API_KEY")
    if not key:
        raise RuntimeError("Provide Covalent API key via --key or COVALENT_API_KEY env var.")

    url = f"https://api.covalenthq.com/v1/{args.chain}/address/{args.address}/transactions_v3/"
    params = {"key": key, "page-size": 1000}
    rows = []
    while True:
        r = requests.get(url, params=params, timeout=30)
        r.raise_for_status()
        data = r.json().get("data", {})
        items = data.get("items", [])
        if not items:
            break
        rows.extend(items)
        if len(items) < 1000:
            break

    if rows:
        pd.DataFrame(rows).to_csv(args.out, index=False)
        print("Saved", args.out, "rows:", len(rows))
    else:
        print("No data.")

if __name__ == "__main__":
    main()
