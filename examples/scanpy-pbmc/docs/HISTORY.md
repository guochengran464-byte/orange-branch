# Project History Archive — scanpy-pbmc

> **冷归档说明（orange-branch v2）**：存放已结案 Stage 的交接过程与历史复盘；冷启动默认不读。

---

## 2026-11-30 · Stage 02 整合晋级（Gate-2）

- 基于 `01_qc_preprocess/v2` 并行评估 `harmony`、`cca`、`scvi`（对比图见 `figures/compare/02_batch_integration/`，完整指标见 `stages/02_batch_integration/DECISION.md`）。
- 决策：`harmony` 胜出并晋级至 `canonical/02_batch_integration.h5ad` 与 `figures/canonical/02_batch_integration__umap_batch.svg`。
- 淘汰记录：`cca` 过度矫正导致 CD14/FCGR3A 单核亚群边界模糊；`scvi` 在 ~9k 细胞规模下对稀有树突状细胞过平滑且耗时较长。

## 2026-11-30 · Stage 01 质控晋级（Gate-2）

- `01_qc_preprocess` 从 `v1`（`pct_mt < 20`，残留凋亡群）收紧至 `v2`（`pct_mt < 15`），晋级至 `canonical/01_qc_preprocess.h5ad` 与 `figures/canonical/01_qc_preprocess__qc_violin.svg`（对比图见 `figures/compare/01_qc_preprocess/`）。
