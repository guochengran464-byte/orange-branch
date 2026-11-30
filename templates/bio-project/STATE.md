# Project State — {{PROJECT_NAME}}

- **Updated at**: YYYY-MM-DD
- **Modality**: (填写组学类型，如 scRNA-seq / scATAC-seq / Long-read / Spatial)
- **Current stage**: `01_qc_filtering`（按实际任务重命名为 `NN_<明确动作>`）
- **Active branch**: `main`

## Active / Running Jobs

| Stage | Run ID | Backend | Job ID | Log | Status |
|---|---|---|---|---|---|
| - | - | - | - | - | 无在跑任务 |

## Stage Progress

| Stage | Active Run | Canonical Output | Key Figures | Status |
|---|---|---|---|---|
| `01_qc_filtering` | `none` | - | `figures/canonical/` | pending |

## Latest Handoff Summary

- 已完成：初始化 `orange-branch` 工作区，大文件存储池位于 `{{DATA_STORE}}`。
- 未决项 / 阻塞：尚未配置原始数据软链，也未按当前组学任务重命名首个 Stage。
- 下一步：按组学任务确认首个 Stage 名（如 RNA 用 `01_qc_preprocess`、ATAC 用 `01_fragment_qc`、长读长用 `01_read_qc_trim`），在 `v1/` 编写 `config.yaml` 与运行脚本。
