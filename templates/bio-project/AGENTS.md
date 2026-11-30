# AGENTS.md — {{PROJECT_NAME}} (orange-branch v0.1)

本仓库采用 **orange-branch** 极简规范管理生信长任务与多 Agent 协作（适用 scRNA / scATAC / 长读长 / 空间 / 多组学）。

## 1. 新对话冷启动（每次开新聊天必做）

禁止上来全盘 `ls -R` 或直接读取大体积 `.h5ad`/`.rds`/`.bam` 文件。按顺序只读以下 3 个文件即可接手：

1. 本文件 `AGENTS.md`（规则、命名与边界）
2. `STATE.md`（当前所处阶段、正在跑的后台/集群 Job、下一步任务）
3. `catalog.yaml`（`canonical/` 中每个主线软链指向的实际版本、内部槽位与对应主线图）

如需了解某阶段历史试错与淘汰原因，再按需读取对应 `stages/<stage>/DECISION.md` 或查看 `figures/compare/<stage>/`。

## 2. 目录地图

- `canonical/`：各 Stage 唯一胜出产物的**软链接**。下游默认只从这里读输入。
- `figures/canonical/`：各 Stage 当前胜出版本的核心图软链（命名 `<stage>__<plot>.<ext>`），汇报/交付直接看这里。
- `figures/compare/<stage>/`：同一 Stage 多版本/多方法对比图软链（命名 `<run_id>__<plot>.<ext>`），评审选方法时直接翻图对比。
- `stages/<NN_明确动作>/`：**必须自解释命名**（如 `01_qc_preprocess`、`02_peak_calling`、`02_longread_align`、`02_batch_integration`；禁止 `01_step1` 等模糊命名）。
  - `DECISION.md`：本 Stage 当前选中版本、横向对比表与淘汰原因（死胡同记录）。
  - `<run_id>/`：每次运行（`v1`/`v2` 或 `harmony`/`cca`/`minimap2`）的自包含目录，含 `config.yaml`、`run.*`、`metrics.json`、`outputs/`。
- `{{DATA_STORE}}`：大文件只读对象池（被 `.gitignore` 忽略）。大文件写入后 `chmod a-w` 锁只读，仓库内只放软链。

## 3. 硬规则

1. **原件只读**：永不覆盖历史 `<run_id>/` 或 `.data_store/` 中已生成的大文件；调参或换方法必须新建 `<run_id>/`。
2. **血缘锁死**：每个 `config.yaml` 必须同时记录 `input.ref`（`canonical/...`）、`input.resolved_run`（解析后的实际 `<stage>/<run_id>`）与所用槽位/格式 `input.slots`。
3. **两道闸门（Git 合并 ≠ 主线晋级）**：
   - 多 Agent 并行探索时，各自在独立 Git 分支 / `git worktree`（`exp/<stage>-<run_id>`）中**只写自己的 `stages/<stage>/<run_id>/`**，禁止在实验分支修改 `canonical/`、`figures/canonical/`、`catalog.yaml`、`STATE.md`。
   - 跑崩或半成品分支**不合入 `main`**；完整跑通的有效分支合入 `main` 存档（零冲突）并将对比图软链到 `figures/compare/<stage>/`；
   - 只有胜出方案才晋级：同步更新 `canonical/` 数据软链、`figures/canonical/` 主线图软链、`catalog.yaml` 与 `DECISION.md`。
4. **状态诚实**：`metrics.json` 分开记录 `compute` / `qc` / `decision`。脚本 `exit 0` 只代表 `compute: succeeded`，不等于 QC 通过或科学晋级。
5. **长任务防重投**：提交后台/集群 Job 前先写入 `metrics.json` 的 `job.job_id` 与 `STATE.md`；对话中断恢复时先查原 Job 状态，未确认结束前禁止盲目重投。
6. **严禁提交大文件**：大二进制文件只能通过软链接登记，`.githooks/pre-commit` 会自动拦截并校验软链。
