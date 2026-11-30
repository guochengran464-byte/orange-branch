# AGENTS.md — scanpy-pbmc (orange-branch v0.1 demo)

本示例展示如何用 **orange-branch** 管理一个多批次 scRNA-seq（PBMC 3 批次）分析项目：
- `01_qc_preprocess`：线性调参迭代（`v1` -> `v2`）
- `02_batch_integration`：多方法横向对比（`harmony` vs `cca` vs `scvi`）

## 冷启动（必读顺序）
1. `AGENTS.md`（本文件）
2. `STATE.md`（当前进度：已完成 `02_batch_integration` 晋级，下一步做 `03_cluster_annotate`）
3. `catalog.yaml`（查看 `canonical/` 数据软链、`figures/canonical/` 主线图软链与内部槽位契约）

## 快速看图入口
- 主线汇报图：`figures/canonical/`（仅含各 Stage 当前胜出版本）
- 评审对比图：`figures/compare/<stage>/`（同一 Stage 多个版本/方法并排翻看）
