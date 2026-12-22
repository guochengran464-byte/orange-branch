# AGENTS.md — {{PROJECT_NAME}} (orange-branch v2)

本仓库采用 **orange-branch v2** 规范管理生信长任务与多 Agent 协作（适用 scRNA / scATAC / 长读长 / 空间 / 多组学）。

## 1. 两段式 O(1) 冷启动（新对话必做）

严禁全盘 `ls -R`、通读历史日志，或直接读取大体积 `.h5ad`/`.rds`/`.bam` 文件。按两段式接手：

1. **Step 0（必读热窗口，固定 ≤ 3.5k tokens）**：只读本文件 `AGENTS.md` 与热快照 `STATE.md`。
2. **Step 1（按任务定向加载）**：确认本次任务后，再按需查阅 `catalog.yaml` 中相关的 `active` 上游条目、目标阶段的 `stages/<stage>/DECISION.md` 与当前 `<run_id>/config.yaml`、`metrics.json`。
3. `docs/HISTORY.md` 为冷归档，**冷启动默认不读**，仅在追查历史细节时按关键词检索。

## 2. 目录地图

- `canonical/`：各 Stage 唯一胜出产物的**软链接**，下游默认只从这里读输入。
- `figures/canonical/`：各 Stage 当前胜出版本的核心图软链（`<stage>__<plot>.<ext>`），**本身即主线图真源**。
- `figures/compare/<stage>/`：同一 Stage 多版本/多方法对比图软链（`<run_id>__<plot>.<ext>`），评审选方法直接翻看。
- `stages/<NN_明确动作>/`：强制自解释命名（如 `01_qc_preprocess`、`02_peak_calling`；禁止 `01_step1` 等模糊名），含 `DECISION.md` 与自包含 `<run_id>/`（`config.yaml`、`run.*`、`metrics.json`、`outputs/`）。
- `docs/HISTORY.md`：已结案 Stage 与已结束 Job 的滚动历史归档。
- `{{DATA_STORE}}`：大文件只读对象池（被 `.gitignore` 忽略），落盘后 `chmod a-w` 锁只读，仓库内只放软链。

## 3. 体积红线与硬规则

1. **冷启动预算红线**（`.githooks/pre-commit` 自动守卫）：
   - `AGENTS.md`：纯静态规则，**≤ 80 行 / ≤ 6 KB**，禁止写入动态阶段进度或候选方案表；
   - `STATE.md`：**原位覆写热快照**，**≤ 120 行 / ≤ 8 KB**，严禁只增不减追加历史流水；已结案阶段与结束/取消的旧 Job 立即滚入 `docs/HISTORY.md`；
   - `catalog.yaml`：仅留 `canonical` 核心语义字段与 `key_slots`，不重复抄录 `figures:` 路径列表。
2. **原件只读**：永不覆盖历史 `<run_id>/` 或 `.data_store/` 已生成大文件；调参或换方法必须新建 `<run_id>/`。
3. **血缘锁死**：`config.yaml` 必须同时记录 `input.ref`、`input.resolved_run` 与 `input.slots`。
4. **两道闸门**：多 Agent 并行探索在独立分支 / `git worktree`（`exp/<stage>-<run_id>`）中**只写自己的 `stages/<stage>/<run_id>/`**，禁止在实验分支修改 `canonical/`、`figures/canonical/`、`catalog.yaml`、`STATE.md` 或 `docs/HISTORY.md`。跑崩/半成品不合入 `main`；有效分支合入 `main` 并在 `figures/compare/<stage>/` 汇聚评审图；仅胜出方案在 `main` 晋级。
5. **状态诚实**：`metrics.json` 分开记录 `compute` / `qc` / `decision`；`exit 0` 不等于 QC 通过或科学晋级。
6. **长任务防重投**：提交前登记 `job_id` 至 `metrics.json` 与 `STATE.md`；恢复时先查原 Job 状态，未确认结束前禁止盲目重投。
7. **严禁提交大文件**：大二进制文件只能通过软链接登记，由 `.githooks/pre-commit` 自动拦截并校验软链。
