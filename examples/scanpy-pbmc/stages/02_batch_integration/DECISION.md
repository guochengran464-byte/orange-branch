# Stage Decision — 02_batch_integration

- **Active run**: `02_batch_integration/harmony`
- **Canonical data**: `canonical/02_batch_integration.h5ad` -> `.data_store/02_batch_integration/harmony/adata.h5ad`
- **Canonical figure**: `figures/canonical/02_batch_integration__umap_batch.svg`
- **Compare figures**: `figures/compare/02_batch_integration/`
- **Upstream input**: `canonical/01_qc_preprocess.h5ad`（`resolved_run: 01_qc_preprocess/v2`）

## Runs Comparison

| Run ID | Method / Stack | Input Slots | Key Params | iLISI ↑ | cLISI ↓ | Batch ASW ↑ | Bio ASW ↑ | Compute | QC | Decision |
|---|---|---|---|---:|---:|---:|---:|---|---|---|
| `harmony` | harmonypy (Python) | `obsm/X_pca` | `n_pcs=30, theta=2.0` | **2.41** | **1.03** | **0.87** | **0.72** | `succeeded` | `pass` | **active** |
| `cca` | Seurat v5 CCA (R) | `layers/counts` | `dims=1:30, k.anchor=5` | 2.58 | 1.19 | 0.89 | 0.58 | `succeeded` | `fail` | `rejected` |
| `scvi` | scvi-tools (Python) | `layers/counts` | `n_latent=20, max_epochs=200` | 2.28 | 1.07 | 0.84 | 0.67 | `succeeded` | `pass` | `rejected` |

## Dead-Ends / Rejection Reasons

- **`cca` 淘汰原因**：虽然批次混合分数（iLISI 2.58）最高，但出现明显过度矫正——CD14+ 与 FCGR3A+ 单核细胞亚群被强行拉混（Bio ASW 降至 0.58）。
- **`scvi` 淘汰原因**：整体可用，但在当前 ~9k 细胞规模下对稀有树突状细胞（pDC/cDC）略有过度平滑，且依赖 GPU 训练时间更长；保留备选。
- **`harmony` 晋级原因**：批次消除充分且完整保留细亚群边界，已晋级至 `canonical/02_batch_integration.h5ad` 与 `figures/canonical/02_batch_integration__umap_batch.svg`。
