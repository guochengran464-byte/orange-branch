# Stage Decision — 01_qc_preprocess

- **Active run**: `01_qc_preprocess/v2`
- **Canonical data**: `canonical/01_qc_preprocess.h5ad` -> `.data_store/01_qc_preprocess/v2/adata.h5ad`
- **Canonical figure**: `figures/canonical/01_qc_preprocess__qc_violin.svg`
- **Compare figures**: `figures/compare/01_qc_preprocess/`

## Runs Comparison

| Run ID | Key Params | Cells Kept | Compute | QC | Decision | Notes |
|---|---|---:|---|---|---|---|
| `v1` | `min_genes=200`, `pct_mt<20` | 9,842 | `succeeded` | `fail` | `rejected` | 高线粒体（15~20%）细胞形成独立低质量簇 |
| `v2` | `min_genes=300`, `pct_mt<15` | 9,120 | `succeeded` | `pass` | `active` | 低质量凋亡簇清除干净，各主要免疫谱系 marker 完整 |

## Dead-Ends / Notes

- **`v1` 淘汰原因**：`pct_mt < 20` 阈值偏松，出现高线粒体低基因数假亚群；收紧为 `v2` 后解决。
- **下游契约**：`v2` 同时保留 `layers/counts`、`X`（log1p）与 `obsm/X_pca`，后续所有整合方法均复用 `01_qc_preprocess/v2`。
