# Metawhale On-Chain Toolkit (Operational/Non-code)

A compact toolkit to reproduce the operational analysis we performed on Metawhale T&S on Polygon.
It contains **standalone scripts** (you can run each one independently) and a **unified runner**
that executes the whole pipeline end-to-end.

> All comments in scripts are in **English**, as requested.

## Contents

- `requirements.txt` — Python deps
- `.env.example` — copy to `.env` and fill keys/URLs if needed
- `minimal_abi.json` — minimal read-only ABI for T&S implementation
- `run_metawhale_pipeline.py` — unified orchestrator
- `scripts/`
  - `merge_transactions_csv.py` — merge explorer CSV exports (transactions / internal)
  - `analyze_internal_tx_light.py` — fast stats from internal CSV (chunked)
  - `full_internal_tx_analysis.py` — the 5-step extended analysis (quality, flows, temporal, join, sink report)
  - `join_internal_with_external.py` — join internal rows to their external callers by `tx_hash`
  - `scan_upgrades.py` — scan for `Upgraded`, `AdminChanged`, `BeaconUpgraded` with chunking
  - `sink_node_readonly.py` — quick read-only calls (owner, paused, signer, payments)
  - `plot_helpers.py` — small helpers for consistent plots
  - `download_internal_blockscout.py` — (optional) download internal tx via Blockscout API with backoff
  - `download_internal_covalent.py` — (optional) Covalent exporter (CSV) if you have an API key
  - `utils.py` — shared utilities (I/O, address checksum, backoff)

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env  # then edit values if you have keys
python run_metawhale_pipeline.py     --proxy 0x1CaeFc860308b58D0B5Bb643d75c807c6a9d3a63     --internal-csv path/to/internal_tx_light.csv     --external-csv  path/to/transactions_merged.csv     --out out_pipeline
```
