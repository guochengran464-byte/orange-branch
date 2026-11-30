# Project State — scanpy-pbmc

- **Updated at**: 2026-11-30
- **Modality**: `scRNA-seq`
- **Current stage**: `03_cluster_annotate`（待启动）
- **Active branch**: `main`

## Active / Running Jobs

| Stage | Run ID | Backend | Job ID | Log | Status |
|---|---|---|---|---|---|
| - | - | - | - | - | 无在跑任务 |

## Stage Progress

| Stage | Active Run | Canonical Output | Key Figures | Status |
|---|---|---|---|---|
| `01_qc_preprocess` | `v2` | `canonical/01_qc_preprocess.h5ad` | `figures/canonical/01_qc_preprocess__qc_violin.svg` | active |
| `02_batch_integration` | `harmony` | `canonical/02_batch_integration.h5ad` | `figures/canonical/02_batch_integration__umap_batch.svg` | active |
| `03_cluster_annotate` | `none` | - | - | next |

## Latest Handoff Summary

- **已完成**：
  - `01_qc_preprocess` 从 `v1`（`pct_mt < 20`）收紧到 `v2`（`pct_mt < 15`），晋级至 `canonical/01_qc_preprocess.h5ad`（对比图见 `figures/compare/01_qc_preprocess/`）。
  - `02_batch_integration` 基于 `01_qc_preprocess/v2` 并行评估了 `harmony`、`cca`、`scvi`；`harmony` 胜出并晋级至 `canonical/02_batch_integration.h5ad`（对比图见 `figures/compare/02_batch_integration/`，结论见 `stages/02_batch_integration/DECISION.md`）。
- **已排除死胡同（切勿重复）**：
  - `01_qc_preprocess/v1`：`pct_mt < 20` 残留明显凋亡细胞群。
  - `02_batch_integration/cca`：过度矫正导致 CD14/FCGR3A 单核亚群边界模糊。
  - `02_batch_integration/scvi`：在当前 ~9k 细胞规模下对稀有树突状细胞过平滑且耗时较长。
- **下一步**：
  - 基于 `canonical/02_batch_integration.h5ad`（`resolved_run: 02_batch_integration/harmony`，使用 `obsm/X_pca_harmony`）启动 `stages/03_cluster_annotate/v1/`。
