#!/usr/bin/env python3
"""Scanpy QC + preprocessing pipeline (01_qc_preprocess/v2, promoted to canonical)."""
from pathlib import Path
import yaml

def main() -> None:
    cfg = yaml.safe_load((Path(__file__).parent / "config.yaml").read_text(encoding="utf-8"))
    print(f"Running {cfg['stage']}/{cfg['run_id']} with max_pct_mt={cfg['params']['max_pct_mt']}")

if __name__ == "__main__":
    main()
