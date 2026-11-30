#!/usr/bin/env python3
"""Harmony integration run (02_batch_integration/harmony, promoted to canonical)."""
from pathlib import Path
import yaml

def main() -> None:
    cfg = yaml.safe_load((Path(__file__).parent / "config.yaml").read_text(encoding="utf-8"))
    print(f"Running {cfg['stage']}/{cfg['run_id']} on {cfg['input']['resolved_run']}")

if __name__ == "__main__":
    main()
