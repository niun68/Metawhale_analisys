#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Merge explorer CSVs in a folder.

Example:
  python merge_transactions_csv.py --folder ./exports --prefix transactions --out transactions_merged.csv
"""
import argparse, os, pandas as pd
from glob import glob

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--folder", default=".", help="Folder where CSVs live")
    ap.add_argument("--prefix", default="transactions", help="Filename prefix to include")
    ap.add_argument("--out", default="transactions_merged.csv", help="Output CSV")
    args = ap.parse_args()

    paths = sorted(glob(os.path.join(args.folder, f"{args.prefix}*.csv")))
    if not paths:
        print("No CSVs found with prefix:", args.prefix)
        return

    dfs = []
    for p in paths:
        try:
            df = pd.read_csv(p)
            df["__source"] = os.path.basename(p)
            dfs.append(df)
            print("Read:", p, "| rows:", len(df))
        except Exception as e:
            print("Skip", p, "error:", e)

    if not dfs:
        print("No readable CSVs.")
        return

    df = pd.concat(dfs, ignore_index=True, sort=False)

    # Attempt to build a sort key
    if "UnixTimestamp" in df.columns:
        df["_date"] = pd.to_datetime(df["UnixTimestamp"], unit="s", errors="coerce", utc=True)
    elif "block_signed_at" in df.columns:
        df["_date"] = pd.to_datetime(df["block_signed_at"], errors="coerce", utc=True)
    elif "DateTime" in df.columns:
        df["_date"] = pd.to_datetime(df["DateTime"], errors="coerce", utc=True)

    if "_date" in df.columns:
        df = df.sort_values(["_date"])

    df.to_csv(args.out, index=False)
    print("Merged ->", args.out, "| rows:", len(df))

if __name__ == "__main__":
    main()
