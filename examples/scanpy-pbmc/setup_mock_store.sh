#!/usr/bin/env bash
# Materialize tiny read-only placeholder files in .data_store/ and wire all demo relative symlinks.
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

mkdir -p "$DEMO_ROOT/canonical" \
         "$DEMO_ROOT/figures/canonical" \
         "$DEMO_ROOT/figures/compare/01_qc_preprocess" \
         "$DEMO_ROOT/figures/compare/02_batch_integration" \
         "$DEMO_ROOT/stages/01_qc_preprocess/v1/outputs" \
         "$DEMO_ROOT/stages/01_qc_preprocess/v2/outputs" \
         "$DEMO_ROOT/stages/02_batch_integration/harmony/outputs" \
         "$DEMO_ROOT/stages/02_batch_integration/cca/outputs" \
         "$DEMO_ROOT/stages/02_batch_integration/scvi/outputs"

ln -sfn "../.data_store/01_qc_preprocess/v2/adata.h5ad" "$DEMO_ROOT/canonical/01_qc_preprocess.h5ad"
ln -sfn "../.data_store/02_batch_integration/harmony/adata.h5ad" "$DEMO_ROOT/canonical/02_batch_integration.h5ad"

ln -sfn "../../../../.data_store/01_qc_preprocess/v1/adata.h5ad" "$DEMO_ROOT/stages/01_qc_preprocess/v1/outputs/adata.h5ad"
ln -sfn "../../../../.data_store/01_qc_preprocess/v2/adata.h5ad" "$DEMO_ROOT/stages/01_qc_preprocess/v2/outputs/adata.h5ad"
ln -sfn "../../../../.data_store/02_batch_integration/harmony/adata.h5ad" "$DEMO_ROOT/stages/02_batch_integration/harmony/outputs/adata.h5ad"
ln -sfn "../../../../.data_store/02_batch_integration/cca/integrated.rds" "$DEMO_ROOT/stages/02_batch_integration/cca/outputs/integrated.rds"
ln -sfn "../../../../.data_store/02_batch_integration/scvi/adata.h5ad" "$DEMO_ROOT/stages/02_batch_integration/scvi/outputs/adata.h5ad"

ln -sfn "../../stages/01_qc_preprocess/v2/outputs/qc_violin.svg" "$DEMO_ROOT/figures/canonical/01_qc_preprocess__qc_violin.svg"
ln -sfn "../../stages/02_batch_integration/harmony/outputs/umap_batch.svg" "$DEMO_ROOT/figures/canonical/02_batch_integration__umap_batch.svg"

ln -sfn "../../../stages/01_qc_preprocess/v1/outputs/qc_violin.svg" "$DEMO_ROOT/figures/compare/01_qc_preprocess/v1__qc_violin.svg"
ln -sfn "../../../stages/01_qc_preprocess/v2/outputs/qc_violin.svg" "$DEMO_ROOT/figures/compare/01_qc_preprocess/v2__qc_violin.svg"
ln -sfn "../../../stages/02_batch_integration/harmony/outputs/umap_batch.svg" "$DEMO_ROOT/figures/compare/02_batch_integration/harmony__umap_batch.svg"
ln -sfn "../../../stages/02_batch_integration/cca/outputs/umap_batch.svg" "$DEMO_ROOT/figures/compare/02_batch_integration/cca__umap_batch.svg"
ln -sfn "../../../stages/02_batch_integration/scvi/outputs/umap_batch.svg" "$DEMO_ROOT/figures/compare/02_batch_integration/scvi__umap_batch.svg"

echo "Demo read-only .data_store and all 14 relative symlinks populated at: $DEMO_ROOT"
