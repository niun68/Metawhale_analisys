#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Lightweight internal-transactions analysis (chunked).

Inputs:
  --csv internal_tx_light.csv (columns: tx_hash, block_height, block_signed_at, from_address, to_address, value, gas_offered, gas_spent)
"""
import argparse, os
import pandas as pd
from collections import Counter
from scripts.plot_helpers import save_barh, save_line

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--csv", required=True)
    ap.add_argument("--out", default="out_internal_light")
    ap.add_argument("--chunksize", type=int, default=200_000)
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    cols = ["tx_hash","block_height","block_signed_at","from_address","to_address","value","gas_offered","gas_spent"]

    from_ctr, to_ctr, daily_ctr = Counter(), Counter(), Counter()
    total = 0

    for chunk in pd.read_csv(args.csv, usecols=cols, chunksize=args.chunksize):
        total += len(chunk)
        from_ctr.update(chunk["from_address"].dropna().astype(str))
        to_ctr.update(chunk["to_address"].dropna().astype(str))

        dt = pd.to_datetime(chunk["block_signed_at"], errors="coerce", utc=True)
        daily_counts = dt.dt.date.value_counts(dropna=True)
        for d, cnt in daily_counts.items():
            daily_ctr[str(d)] += int(cnt)

    # Save summary CSV
    summary = pd.DataFrame({
        "total_rows":[total],
        "unique_senders":[len(from_ctr)],
        "unique_receivers":[len(to_ctr)]
    })
    summary.to_csv(os.path.join(args.out,"internal_tx_summary.csv"), index=False)

    # Top senders/receivers plots
    top_from = from_ctr.most_common(20)
    top_to = to_ctr.most_common(20)
    save_barh([a for a,_ in top_from], [c for _,c in top_from], os.path.join(args.out,"top_senders.png"), xlabel="count", title="Top senders (internal)")
    save_barh([a for a,_ in top_to],   [c for _,c in top_to],   os.path.join(args.out,"top_receivers.png"), xlabel="count", title="Top receivers (internal)")

    # Daily trend
    if daily_ctr:
        dates = sorted(daily_ctr.keys())
        counts = [daily_ctr[d] for d in dates]
        save_line(dates, counts, os.path.join(args.out,"daily_trend.png"), ylabel="internal tx count", title="Daily internal tx")

    print("Done. Outputs in", args.out)

if __name__ == "__main__":
    main()
