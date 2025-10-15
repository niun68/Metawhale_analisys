#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Join internal transactions with external triggering tx by `tx_hash`.
"""
import argparse, os, pandas as pd

def normalize_cols(df):
    cols = {c.lower(): c for c in df.columns}
    rename = {}
    if "txhash" in cols: rename[cols["txhash"]] = "tx_hash"
    if "tx_hash" in cols: rename[cols["tx_hash"]] = "tx_hash"
    if "fromaddress" in cols: rename[cols["fromaddress"]] = "external_caller"
    if "from_address" in cols: rename[cols["from_address"]] = "external_caller"
    return df.rename(columns=rename)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--internal", required=True)
    ap.add_argument("--external", required=True)
    ap.add_argument("--out", default="out_internal_analysis")
    ap.add_argument("--chunksize", type=int, default=250_000)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)

    ext = pd.read_csv(args.external)
    ext = normalize_cols(ext)
    keep = ext[["tx_hash","external_caller"]].dropna().drop_duplicates()
    if keep.empty:
        if "TxHash" in ext.columns:
            ext["tx_hash"] = ext["TxHash"]
        if "FromAddress" in ext.columns:
            ext["external_caller"] = ext["FromAddress"]
        keep = ext[["tx_hash","external_caller"]].dropna().drop_duplicates()

    index = dict(zip(keep["tx_hash"].astype(str), keep["external_caller"].astype(str)))

    out_path = os.path.join(args.out, "internal_with_external.csv")
    first = True
    usecols = ["tx_hash","block_signed_at","from_address","to_address","value","gas_spent"]
    for chunk in pd.read_csv(args.internal, usecols=usecols, chunksize=args.chunksize):
        chunk["external_caller"] = chunk["tx_hash"].astype(str).map(index)
        if first:
            chunk.to_csv(out_path, index=False, mode="w")
            first = False
        else:
            chunk.to_csv(out_path, index=False, mode="a", header=False)

    print("Saved", out_path)

if __name__ == "__main__":
    main()
