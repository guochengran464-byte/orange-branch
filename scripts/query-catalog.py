#!/usr/bin/env python3
"""Query orange-branch catalog.yaml on demand without loading the entire file into context.

Zero external dependencies (Python 3 standard library only; works without PyYAML).

Usage:
  python3 scripts/query-catalog.py catalog.yaml --active
  python3 scripts/query-catalog.py catalog.yaml --stage 02_batch_integration
  python3 scripts/query-catalog.py catalog.yaml --summary
"""

from __future__ import annotations

import argparse
import pathlib
import re
import sys


def parse_canonical_blocks(text: str) -> tuple[dict[str, str], list[dict]]:
    """Extract top-level header scalars and 2-space-indented entries under `canonical:`."""
    header: dict[str, str] = {}
    entries: list[dict] = []

    lines = text.splitlines()
    in_canonical = False
    cur_name: str | None = None
    cur_lines: list[str] = []

    def flush() -> None:
        nonlocal cur_name, cur_lines
        if cur_name is None:
            return
        block_text = "\n".join(cur_lines)
        status_m = re.search(r"^\s+status:\s*([^\s#]+)", block_text, re.M)
        run_m = re.search(r"^\s+resolved_run:\s*(.+?)\s*$", block_text, re.M)
        sym_m = re.search(r"^\s+symlink:\s*(.+?)\s*$", block_text, re.M)
        sum_m = re.search(r"^\s+summary:\s*(.+?)\s*$", block_text, re.M)
        entries.append(
            {
                "name": cur_name,
                "status": (status_m.group(1).strip("\"'") if status_m else "active"),
                "resolved_run": (run_m.group(1).strip("\"'") if run_m else "-"),
                "symlink": (sym_m.group(1).strip("\"'") if sym_m else "-"),
                "summary": (sum_m.group(1).strip("\"'") if sum_m else ""),
                "raw": block_text,
            }
        )
        cur_name = None
        cur_lines = []

    for line in lines:
        if not in_canonical:
            if re.match(r"^canonical:\s*(\{\}\s*)?(#.*)?$", line):
                in_canonical = True
                continue
            m = re.match(r"^([A-Za-z0-9_-]+):\s*(.+?)\s*$", line)
            if m:
                header[m.group(1)] = m.group(2)
            continue

        # Left `canonical:` when another top-level key starts
        if line and not line.startswith(" ") and not line.startswith("#"):
            flush()
            in_canonical = False
            continue

        entry_m = re.match(r"^  ([A-Za-z0-9_.-]+):\s*(#.*)?$", line)
        if entry_m:
            flush()
            cur_name = entry_m.group(1)
            cur_lines = [line]
        elif cur_name is not None:
            cur_lines.append(line)

    flush()
    return header, entries


def main() -> int:
    parser = argparse.ArgumentParser(description="On-demand reader for orange-branch catalog.yaml")
    parser.add_argument("catalog", nargs="?", default="catalog.yaml", help="Path to catalog.yaml")
    parser.add_argument("--active", action="store_true", help="Show only entries with status=active")
    parser.add_argument("--stage", action="append", default=[], help="Filter by stage key (substring match, repeatable)")
    parser.add_argument("--summary", action="store_true", help="Compact 1-line-per-entry table")
    parser.add_argument("--no-figures", action="store_true", help="Strip legacy figures: lists when printing raw YAML")
    args = parser.parse_args()

    path = pathlib.Path(args.catalog)
    if not path.is_file():
        print(f"ERROR: catalog file not found: {path}", file=sys.stderr)
        return 2

    header, entries = parse_canonical_blocks(path.read_text(encoding="utf-8"))

    filtered = entries
    if args.active:
        filtered = [e for e in filtered if e["status"].lower() == "active"]
    if args.stage:
        needles = [s.lower() for s in args.stage]
        filtered = [e for e in filtered if any(n in e["name"].lower() for n in needles)]

    proj = header.get("project", "unknown")
    mod = header.get("modality", "unknown")
    ver = header.get("schema_version", "?")
    print(f"# project={proj} modality={mod} schema={ver} matched={len(filtered)}/{len(entries)}")

    if not filtered:
        return 0

    if args.summary or (not args.stage and not args.active):
        print(f"{'Stage':36s} {'Status':11s} {'Resolved Run':32s} Symlink")
        print("-" * 105)
        for e in filtered:
            print(f"{e['name']:36s} {e['status']:11s} {e['resolved_run']:32s} {e['symlink']}")
        return 0

    for e in filtered:
        raw = e["raw"]
        if args.no_figures:
            out_lines = []
            skipping = False
            for ln in raw.splitlines():
                if re.match(r"^    figures:\s*$", ln):
                    skipping = True
                    continue
                if skipping:
                    if re.match(r"^      - ", ln) or not ln.strip():
                        continue
                    skipping = False
                out_lines.append(ln)
            raw = "\n".join(out_lines)
        print(raw)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
