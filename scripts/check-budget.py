#!/usr/bin/env python3
"""Check orange-branch v2 cold-start file budgets and estimated tokens.

Zero external dependencies (Python 3 standard library only).

Usage:
  python3 scripts/check-budget.py [workspace_dir] [--strict]
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys

CJK_RE = re.compile(r"[\u4e00-\u9fff\u3000-\u303f\uff00-\uffef]")

# (filename, tier, max_lines, max_kb, severity)
SPECS = [
    ("AGENTS.md", "hot", 80, 6, "error"),
    ("STATE.md", "hot", 120, 8, "error"),
    ("catalog.yaml", "warm", 200, 12, "warn"),
    ("docs/HISTORY.md", "cold", None, None, "info"),
]


def measure(path: pathlib.Path) -> dict:
    text = path.read_text(encoding="utf-8", errors="replace")
    raw_bytes = len(text.encode("utf-8"))
    lines = text.count("\n") + (0 if (not text or text.endswith("\n")) else 1)
    cjk = len(CJK_RE.findall(text))
    other = len(text) - cjk
    # Empirical ranges for mixed Chinese/English/Markdown/YAML:
    # Gemini / o200k_base ~ 0.85 tok/CJK + non-CJK / 3.6
    # Claude / cl100k_base ~ 1.35 tok/CJK + non-CJK / 3.2
    tok_low = int(cjk * 0.85 + other / 3.6)
    tok_high = int(cjk * 1.35 + other / 3.2)
    return {
        "bytes": raw_bytes,
        "kb": raw_bytes / 1024.0,
        "lines": lines,
        "cjk": cjk,
        "other": other,
        "tok_low": tok_low,
        "tok_high": tok_high,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Audit orange-branch v2 cold-start budgets.")
    parser.add_argument("workspace", nargs="?", default=".", help="Workspace root directory (default: .)")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero on warnings too")
    args = parser.parse_args()

    root = pathlib.Path(args.workspace).resolve()
    if not root.is_dir():
        print(f"ERROR: workspace directory not found: {root}", file=sys.stderr)
        return 2

    print(f"orange-branch v2 cold-start budget report: {root}\n")
    print(f"{'File':18s} {'Tier':5s} {'Lines':>6s} {'Size':>8s} {'Est. Tokens':>16s}  Status")
    print("-" * 74)

    hot_low = hot_high = 0
    all_low = all_high = 0
    errors = 0
    warnings = 0

    for rel, tier, max_lines, max_kb, severity in SPECS:
        p = root / rel
        if not p.exists():
            status = "MISSING" if tier == "hot" else "absent"
            print(f"{rel:18s} {tier:5s} {'-':>6s} {'-':>8s} {'-':>16s}  {status}")
            continue

        m = measure(p)
        tok_str = f"~{m['tok_low']:,}-{m['tok_high']:,}"
        if tier == "hot":
            hot_low += m["tok_low"]
            hot_high += m["tok_high"]
        if tier in ("hot", "warm"):
            all_low += m["tok_low"]
            all_high += m["tok_high"]

        over = False
        reasons = []
        if max_lines is not None and m["lines"] > max_lines:
            over = True
            reasons.append(f"lines {m['lines']}>{max_lines}")
        if max_kb is not None and m["bytes"] > max_kb * 1024:
            over = True
            reasons.append(f"size {m['kb']:.1f}KB>{max_kb}KB")

        if over:
            tag = "OVER (BLOCK)" if severity == "error" else "OVER (WARN)"
            status = f"{tag}: {', '.join(reasons)}"
            if severity == "error":
                errors += 1
            else:
                warnings += 1
        else:
            status = "OK" if tier != "cold" else "cold archive (not preloaded)"

        print(f"{rel:18s} {tier:5s} {m['lines']:6d} {m['kb']:6.1f}KB {tok_str:>16s}  {status}")

    print("-" * 74)
    print(f"Step 0 Hot Cold-Start (AGENTS.md + STATE.md) : ~{hot_low:,} - {hot_high:,} tokens")
    print(f"Hot + Full catalog.yaml                      : ~{all_low:,} - {all_high:,} tokens")

    if errors:
        print(f"\nFAIL: {errors} hot-layer budget violation(s). Archive closed history into docs/HISTORY.md.")
        return 1
    if warnings and args.strict:
        print(f"\nWARN (strict): {warnings} warm-layer warning(s).")
        return 1
    print("\nPASS: Cold-start budget within orange-branch v2 bounds.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
