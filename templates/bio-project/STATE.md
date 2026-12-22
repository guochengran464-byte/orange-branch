# Project State — {{PROJECT_NAME}}

> **热快照规则（orange-branch v2）**：本文件强制**原位覆写**，保持 ≤ 100 行 / ≤ 6 KB。严禁向尾部/顶部不断追加历史日志；已结案阶段与已结束/取消的 Job 请迁入 [docs/HISTORY.md](docs/HISTORY.md)。

- **Updated at**: YYYY-MM-DD
- **Modality**: (填写组学类型，如 scRNA-seq / scATAC-seq / Long-read / Spatial)
- **Current focus**: `01_qc_filtering`（按实际任务重命名为 `NN_<明确动作>`）
- **Active branch**: `main`

## Active / Running Jobs

| Stage | Run ID | Backend | Job ID | Log | Status |
|---|---|---|---|---|---|
| - | - | - | - | - | 无在跑任务 |

## Current Focus & Pending Decisions

- **正在推进**：初始化 `orange-branch v2` 工作区，大文件对象池位于 `{{DATA_STORE}}`。
- **待用户拍板**：尚未配置原始数据软链，也未按当前组学任务重命名首个 Stage。
- **下一步**：确认首个 Stage 名称（如 `01_qc_preprocess` / `01_fragment_qc` / `01_read_qc_trim`），在 `v1/` 编写 `config.yaml` 与运行脚本。

## Milestone Summary（按大阶段折叠，最多 ~10 行）

| 阶段区间 | 主线 Active Run | 核心产物（`canonical/`） | 决策卡 | 状态 |
|---|---|---|---|---|
| `01_qc_filtering` | `none` | - | `stages/01_qc_filtering/DECISION.md` | pending |
