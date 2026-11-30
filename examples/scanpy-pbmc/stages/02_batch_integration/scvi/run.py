#!/usr/bin/env python3
"""scVI integration run (02_batch_integration/scvi, rejected on small cohort)."""
from pathlib import Path
import yaml

def main() -> None:
    cfg = yaml.safe_load((Path(__file__).parent / "config.yaml").read_text(encoding="utf-8"))
    print(f"Running {cfg['stage']}/{cfg['run_id']} using raw counts from {cfg['input']['resolved_run']}")

if __name__ == "__main__":
    main()
