# Project State — scanpy-pbmc

> **热快照规则（orange-branch v2）**：原位覆写，保持 ≤ 100 行 / ≤ 6 KB；已结案细节已滚动归档至 [docs/HISTORY.md](docs/HISTORY.md)。

- **Updated at**: 2026-12-22
- **Modality**: `scRNA-seq`
- **Current focus**: `03_cluster_annotate`（待启动）
- **Active branch**: `main`

## Active / Running Jobs

| Stage | Run ID | Backend | Job ID | Log | Status |
|---|---|---|---|---|---|
| - | - | - | - | - | 无在跑任务 |

## Current Focus & Pending Decisions

- **正在推进**：筹备 `stages/03_cluster_annotate/v1/`，输入锁死为 `canonical/02_batch_integration.h5ad`（`resolved_run: 02_batch_integration/harmony`，槽位 `obsm/X_pca_harmony`）。
- **待用户拍板**：无未决评审；Stage 01–02 均已通过 Gate-2 晋级。
- **关键避坑提醒**：`01_qc_preprocess/v1`（`pct_mt < 20` 残留凋亡群）、`02_batch_integration/cca`（单核边界过度矫正）、`02_batch_integration/scvi`（稀有 DC 过平滑）均已淘汰，勿重复尝试。

## Milestone Summary

| Stage | Active Run | Canonical Output | Decision Card | Status |
|---|---|---|---|---|
| `01_qc_preprocess` | `v2` | `canonical/01_qc_preprocess.h5ad` | `stages/01_qc_preprocess/DECISION.md` | active |
| `02_batch_integration` | `harmony` | `canonical/02_batch_integration.h5ad` | `stages/02_batch_integration/DECISION.md` | active |
| `03_cluster_annotate` | `none` | - | - | next |
