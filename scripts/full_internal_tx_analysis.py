#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Five-step extended analysis on internal tx CSV and external merge.
"""
import argparse, os
import pandas as pd
from collections import Counter
from scripts.plot_helpers import save_barh, save_line
from scripts.utils import ensure_dir, write_json

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--internal", required=True)
    ap.add_argument("--external", required=True)
    ap.add_argument("--out", default="out_internal_analysis")
    ap.add_argument("--top", type=int, default=100)
    ap.add_argument("--chunksize", type=int, default=200_000)
    ap.add_argument("--proxy", required=True)
    args = ap.parse_args()

    ensure_dir(args.out)
    cols = ["tx_hash","block_height","block_signed_at","from_address","to_address","value","gas_offered","gas_spent"]

    print("== Metawhale Internal TX — Full Analysis ==")
    # 1) Date quality
    print(">> 1) Date quality audit")
    bad_dates = 0
    total = 0
    daily_ctr = Counter()
    for chunk in pd.read_csv(args.internal, usecols=cols, chunksize=args.chunksize):
        total += len(chunk)
        dt = pd.to_datetime(chunk["block_signed_at"], errors="coerce", utc=True)
        bad_dates += dt.isna().sum()
        daily = dt.dt.date.value_counts(dropna=True)
        for d,c in daily.items():
            daily_ctr[str(d)] += int(c)
    print(f"   - Total rows: {total}")
    print(f"   - Bad/NaT dates: {bad_dates}")

    # Save daily trend
    if daily_ctr:
        days = sorted(daily_ctr)
        counts = [daily_ctr[d] for d in days]
        save_line(days, counts, os.path.join(args.out,"daily_trend.png"), ylabel="internal tx", title="Daily internal tx (all)")
        pd.DataFrame({"date":days,"count":counts}).to_csv(os.path.join(args.out,"daily_counts.csv"), index=False)

    # 2) Top flows
    print(">> 2) Top flows (top", args.top, ")")
    flow_ctr = Counter()
    for chunk in pd.read_csv(args.internal, usecols=["from_address","to_address"], chunksize=args.chunksize):
        pairs = chunk.groupby(["from_address","to_address"]).size()
        flow_ctr.update({(a,b):int(c) for (a,b),c in pairs.items()})
    top_flows = flow_ctr.most_common(args.top)
    pd.DataFrame([{"from":a,"to":b,"count":c} for (a,b),c in top_flows]).to_csv(os.path.join(args.out,"top_flows_100.csv"), index=False)
    save_barh([f"{a[:6]}… → {b[:6]}…" for (a,b),_ in top_flows], [c for _,c in top_flows], os.path.join(args.out,"top_flows_100.png"), xlabel="count", title="Top internal flows")

    # 3) Interval analysis
    print(">> 3) Interval analysis (weekly & monthly)")
    weekly_send = Counter()
    monthly_recv = Counter()
    for chunk in pd.read_csv(args.internal, usecols=cols, chunksize=args.chunksize):
        dt = pd.to_datetime(chunk["block_signed_at"], errors="coerce", utc=True)
        chunk = chunk.assign(_date=dt.dt.date, _week=dt.dt.to_period("W").astype(str), _month=dt.dt.to_period("M").astype(str))
        weekly = chunk.groupby(["_week","from_address"]).size()
        for (w,a), c in weekly.items():
            weekly_send[(w,a)] += int(c)
        monthly = chunk.groupby(["_month","to_address"]).size()
        for (m,b), c in monthly.items():
            monthly_recv[(m,b)] += int(c)

    pd.DataFrame([{"week":w,"from":a,"count":c} for (w,a),c in weekly_send.items()]).to_csv(os.path.join(args.out,"weekly_top_senders.csv"), index=False)
    pd.DataFrame([{"month":m,"to":b,"count":c} for (m,b),c in monthly_recv.items()]).to_csv(os.path.join(args.out,"monthly_top_receivers.csv"), index=False)

    # 4) Join internal with external
    print(">> 4) Join internal with external txs (to get external caller)")
    ext = pd.read_csv(args.external)
    if "tx_hash" not in ext.columns and "TxHash" in ext.columns:
        ext["tx_hash"] = ext["TxHash"]
    if "external_caller" not in ext.columns:
        if "from_address" in ext.columns: ext["external_caller"] = ext["from_address"]
        elif "FromAddress" in ext.columns: ext["external_caller"] = ext["FromAddress"]
    ext_idx = dict(zip(ext["tx_hash"].astype(str), ext["external_caller"].astype(str)))

    out_join = os.path.join(args.out,"internal_with_external.csv")
    first = True
    use = ["tx_hash","block_signed_at","from_address","to_address","value","gas_spent"]
    for chunk in pd.read_csv(args.internal, usecols=use, chunksize=args.chunksize):
        chunk["tx_hash"] = chunk["tx_hash"].astype("string")
        chunk["external_caller"] = chunk["tx_hash"].map(ext_idx)
        if first:
            chunk.to_csv(out_join, index=False, mode="w")
            first = False
        else:
            chunk.to_csv(out_join, index=False, mode="a", header=False)
    print(f"   - Saved {out_join}")

    # 5) Sink-node report
    print(">> 5) Sink-node inspection")
    sink = args.proxy
    inbound, outbound = 0, 0
    for chunk in pd.read_csv(args.internal, usecols=["from_address","to_address"], chunksize=args.chunksize):
        inbound += (chunk["to_address"] == sink).sum()
        outbound += (chunk["from_address"] == sink).sum()
    report = {"sink_address": sink, "inbound_count": int(inbound), "outbound_count": int(outbound)}
    write_json(report, os.path.join(args.out,"sink_node_report.json"))
    print("   - Saved", os.path.join(args.out,"sink_node_report.json"))

    print("== Done. Outputs in:", args.out)

if __name__ == "__main__":
    main()
