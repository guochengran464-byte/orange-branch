# AGENTS.md — scanpy-pbmc (orange-branch v2 demo)

本示例展示如何用 **orange-branch v2** 管理多批次 scRNA-seq（PBMC 3 批次）分析项目，并保持冷启动 O(1) 恒定预算：
- `01_qc_preprocess`：线性调参迭代（`v1` → `v2`）
- `02_batch_integration`：多方法横向对比（`harmony` vs `cca` vs `scvi`）

## 两段式 O(1) 冷启动
1. **Step 0（热窗口）**：先读本文件 `AGENTS.md`（≤ 80 行）与热快照 `STATE.md`（≤ 120 行）。
2. **Step 1（按需加载）**：确认本轮任务后，按需读取 `catalog.yaml` 中相关的 `active` 条目及目标 `stages/<stage>/DECISION.md`。
3. `docs/HISTORY.md` 为冷归档，冷启动默认不读，追查历史交接时再按需检索。

## 快速看图入口
- 主线汇报图：`figures/canonical/`（各 Stage 当前胜出版本，本身即真源）
- 评审对比图：`figures/compare/<stage>/`（同一 Stage 多个版本/方法并排翻看）
