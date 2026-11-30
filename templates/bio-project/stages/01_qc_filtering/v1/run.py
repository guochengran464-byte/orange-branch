#!/usr/bin/env python3
"""Minimal run.py skeleton for an orange-branch stage run.

Pattern:
1. Read parameters from ./config.yaml
2. Load upstream data from config["input"]["ref"]
3. Write large artifacts into .data_store/<stage>/<run_id>/ and chmod a-w
4. Create relative symlinks in ./outputs/ (and link comparison plots into figures/compare/<stage>/)
5. Write summary metrics + status to ./metrics.json
"""

from pathlib import Path
import json


def main() -> None:
    run_dir = Path(__file__).resolve().parent
    print(f"[orange-branch] Skeleton run at {run_dir}")
    metrics_path = run_dir / "metrics.json"
    if metrics_path.exists():
        data = json.loads(metrics_path.read_text(encoding="utf-8"))
        print(f"Current status: {data.get('status')}")


if __name__ == "__main__":
    main()
