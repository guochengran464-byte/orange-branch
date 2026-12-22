#!/usr/bin/env bash
# Initialize a new orange-branch v2 bioinformatics project.
# Usage:
#   ./scripts/init-project.sh <target_dir> [--data-store <external_store_dir>]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
TEMPLATE_DIR="$REPO_ROOT/templates/bio-project"

if [ $# -lt 1 ]; then
  echo "Usage: $0 <target_dir> [--data-store <external_store_dir>]" >&2
  exit 1
fi

TARGET_DIR="$1"
shift

EXTERNAL_STORE=""
while [ $# -gt 0 ]; do
  case "$1" in
    --data-store)
      EXTERNAL_STORE="${2:-}"
      shift 2
      ;;
    *)
      echo "Unknown argument: $1" >&2
      exit 1
      ;;
  esac
done

if [ -e "$TARGET_DIR" ] && [ "$(ls -A "$TARGET_DIR" 2>/dev/null || true)" != "" ]; then
  echo "ERROR: target directory already exists and is not empty: $TARGET_DIR" >&2
  exit 1
fi

mkdir -p "$TARGET_DIR"
cp -R "$TEMPLATE_DIR/." "$TARGET_DIR/"
cp "$SCRIPT_DIR/pre-commit" "$TARGET_DIR/.githooks/pre-commit"
chmod +x "$TARGET_DIR/.githooks/pre-commit"

PROJECT_NAME="$(basename "$(cd "$TARGET_DIR" && pwd)")"

# Configure data store
if [ -n "$EXTERNAL_STORE" ]; then
  mkdir -p "$EXTERNAL_STORE"
  ln -s "$EXTERNAL_STORE" "$TARGET_DIR/.data_store"
  STORE_DISPLAY="$EXTERNAL_STORE"
else
  mkdir -p "$TARGET_DIR/.data_store"
  STORE_DISPLAY=".data_store"
fi

# Replace template placeholders portably (python3)
if command -v python3 >/dev/null 2>&1; then
  python3 - "$TARGET_DIR" "$PROJECT_NAME" "$STORE_DISPLAY" <<'PY'
import pathlib, sys
root = pathlib.Path(sys.argv[1])
name = sys.argv[2]
store = sys.argv[3]
for rel in ("catalog.yaml", "STATE.md", "AGENTS.md", "docs/HISTORY.md"):
    p = root / rel
    if p.exists():
        text = p.read_text(encoding="utf-8")
        text = text.replace("{{PROJECT_NAME}}", name).replace("{{DATA_STORE}}", store)
        p.write_text(text, encoding="utf-8")
PY
fi

# Initialize Git repository and wire hooks
(
  cd "$TARGET_DIR"
  git init -b main >/dev/null 2>&1 || git init >/dev/null 2>&1
  git config core.hooksPath .githooks
)

echo "Initialized orange-branch v2 project at: $TARGET_DIR"
echo "  - Project name : $PROJECT_NAME"
echo "  - Data store   : $STORE_DISPLAY (git-ignored, use symlinks in canonical/ & outputs/)"
echo "  - Cold archive : docs/HISTORY.md (roll closed stages & finished jobs here)"
echo "  - Git hook     : .githooks/pre-commit enabled (bio binaries + symlinks + v2 cold-start budgets)"
echo "Next: cd \"$TARGET_DIR\" && git add . && git commit -m 'init: orange-branch v2 workspace'"
