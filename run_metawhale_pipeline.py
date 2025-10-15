#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Unified runner that chains the key steps.
"""
import argparse, os, subprocess, sys

def run(cmd):
    print(">>", " ".join(cmd))
    r = subprocess.run(cmd, check=False)
    if r.returncode != 0:
        print("Command failed with code", r.returncode)
        sys.exit(r.returncode)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--proxy", required=True)
    ap.add_argument("--internal-csv", required=True)
    ap.add_argument("--external-csv", required=True)
    ap.add_argument("--out", default="out_pipeline")
    args = ap.parse_args()

    os.makedirs(args.out, exist_ok=True)
    run(["python", "scripts/analyze_internal_tx_light.py", "--csv", args.internal_csv, "--out", os.path.join(args.out,"light")])
    run(["python", "scripts/full_internal_tx_analysis.py",
         "--internal", args.internal_csv,
         "--external", args.external_csv,
         "--proxy", args.proxy,
         "--out", os.path.join(args.out,"full")])
    run(["python", "scripts/sink_node_readonly.py",
         "--proxy", args.proxy,
         "--abi", "minimal_abi.json",
         "--out", os.path.join(args.out,"readonly")])
    print("\nAll done. See:", args.out)

if __name__ == "__main__":
    main()
