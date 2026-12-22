#!/usr/bin/env bash
# Materialize tiny read-only placeholder files in .data_store/ so demo symlinks resolve cleanly.
set -euo pipefail

DEMO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
STORE="$DEMO_ROOT/.data_store"

make_readonly_placeholder() {
  local rel="$1"
  local desc="$2"
  local target="$STORE/$rel"
  mkdir -p "$(dirname "$target")"
  if [ -e "$target" ]; then
    chmod u+w "$target"
  fi
  printf '# orange-branch demo placeholder: %s\n' "$desc" > "$target"
  chmod a-w "$target"
}

make_readonly_placeholder "01_qc_preprocess/v1/adata.h5ad" "01_qc_preprocess/v1 (pct_mt < 20, rejected)"
make_readonly_placeholder "01_qc_preprocess/v2/adata.h5ad" "01_qc_preprocess/v2 (pct_mt < 15, active)"
make_readonly_placeholder "02_batch_integration/harmony/adata.h5ad" "02_batch_integration/harmony (active)"
make_readonly_placeholder "02_batch_integration/cca/integrated.rds" "02_batch_integration/cca (rejected)"
make_readonly_placeholder "02_batch_integration/scvi/adata.h5ad" "02_batch_integration/scvi (rejected)"

echo "Demo read-only .data_store populated at: $STORE"
