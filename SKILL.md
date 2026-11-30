---
name: orange-branch
description: "Operate an orange-branch bioinformatics workspace across long-running conversations and parallel agents (scRNA, scATAC, long-read, spatial, multi-omics): 3-file cold start, self-explanatory stage naming, Git branch/worktree isolation, two-gate merge & canonical/figures symlink promotion, and resolved_run lineage checks."
metadata:
  version: "0.1.0"
---

# orange-branch · Agent 操作规范

用于在长周期多组学生信分析（scRNA / scATAC / 长读长 / 空间等）中实现**跨对话秒接手**、**多 Agent 并行探索零冲突**与**集中软链看图**。

本 skill 自带完整规范与脚手架：
- 详细规范：[SPEC.md](SPEC.md)
- 新项目一键初始化：[scripts/init-project.sh](scripts/init-project.sh)（搭配模板 [templates/bio-project/](templates/bio-project/) 与防大文件钩子 [scripts/pre-commit](scripts/pre-commit)）
- 单细胞参考示例：[examples/scanpy-pbmc/](examples/scanpy-pbmc/)

## 1. 冷启动（新对话必做，顺序固定）

严禁默认全盘递归目录或直接读取大体积 `.h5ad` / `.rds` / `.bam` 文件。先按顺序只读 3 个入口文件：

1. `AGENTS.md`：确认目录位置、存储池路径与操作红线。
2. `STATE.md`：确认组学类型、当前 Stage、是否有未结束的后台/集群 Job、上次交接结论与下一步任务。
3. `catalog.yaml`：确认 `canonical/` 下各主线软链指向的实际 `<stage>/<run_id>`、内部槽位（`slots`）与主线图清单。

需要了解某 Stage 历史试错或避免重复踩坑时，再读取 `stages/<stage>/DECISION.md` 或查看 `figures/compare/<stage>/`。

## 2. Stage 命名红线（一眼看懂在跑什么）

新建 Stage 必须采用 **`NN_<明确动作>`**（如 `01_qc_preprocess`、`02_batch_integration`、`02_peak_calling`、`02_longread_align`、`03_sv_calling`）。**严禁**使用 `01_step1`、`02_analysis`、`03_output` 等模糊命名。

## 3. 发起新实验（单线程调参 or 多 Agent 并行）

每个 Stage 统一采用 `stages/<stage>/<run_id>/` 结构（调参用 `v1`/`v2`，多方法对比用 `harmony`/`cca`/`scvi` 或 `minimap2`/`pbmm2`）：

1. **绝不覆盖历史**：新建 `stages/<stage>/<run_id>/`，配齐 `config.yaml`、`run.*`（`.py`/`.R`/`.sh`）、`metrics.json`、`outputs/`。
2. **血缘锁死**：在 `config.yaml` 中写明 `input.ref`（如 `canonical/01_qc_preprocess.h5ad`）、解析出的真实上游版本 `input.resolved_run`（如 `01_qc_preprocess/v2`），以及实际读取的槽位/格式 `input.slots`。
3. **检查上游过期**：若发现既有 Run 的 `resolved_run` 与当前 `catalog.yaml` 不一致，必须明确提醒用户，不得静默混用。
4. **并行隔离**：多 Agent 同阶段试不同方法时，各自开独立 Git 分支 / `git worktree`（`exp/<stage>-<run_id>`）。Worker 分支**只能写自己的 `stages/<stage>/<run_id>/` 和 `.data_store/<stage>/<run_id>/`**，禁止修改 `canonical/`、`figures/canonical/`、`catalog.yaml` 或 `STATE.md`。
5. **大文件走只读池 + 软链**：大二进制产物写入 `.data_store/<stage>/<run_id>/` 后执行 `chmod a-w` 锁只读，只在 `outputs/` 中提交相对软链。

## 4. 运行与长任务监控

- 提交远程/后台 Job 前，先更新本 Run 的 `metrics.json`（`job.backend`、`job.job_id`、`job.log`、`status.compute: "running"`）及 `STATE.md`。
- 断线或新对话接手时，先核查原 `job_id` 状态；未确认旧 Job 终止前禁止盲目重投。
- 脚本退出码为 0 只写 `compute: "succeeded"`；`qc` 须基于真实指标与图表评估；`decision` 须在对比或用户确认后才能置为 `active` 或 `rejected`。

## 5. 两道闸门与集中看图同步（`canonical/` + `figures/`）

1. **第一道闸门（Git Merge + 对比图汇聚）**：
   - 跑崩、报错、半成品分支**不合入 `main`**，留在原分支排查或丢弃。
   - 完整跑通的有效实验分支合并进 `main`（因各自独立 `<run_id>/` 目录，天然无冲突），并将需要横向评审的关键图以相对软链形式挂入 `figures/compare/<stage>/<run_id>__<plot>.<ext>`，方便用户在一个文件夹里快速翻图对比。
2. **第二道闸门（Promote to Canonical）**：
   - 横向对比完成后，仅胜出方案在 `main` 上晋级：
     - 更新 `canonical/<stage>.<ext>` 数据软链指向胜出大文件；
     - 同步更新 `figures/canonical/<stage>__<plot>.<ext>` 软链指向胜出 Run 的核心图（并清理该 Stage 已被取代版本的旧主线图软链）；
     - 更新 `catalog.yaml` 对应条目（`resolved_run`、`target`、`slots`、`figures`、`parents`）；
     - 更新 `stages/<stage>/DECISION.md`（写清胜出方案、指标对比表、落选方案的淘汰原因）；
     - 胜出 Run 的 `metrics.json` 置 `decision: "active"`，落选 Run 置 `decision: "rejected"`；
     - 更新 `STATE.md` 后做一次清晰 commit（如 `promote(02_batch_integration): select harmony over cca and scvi`）。

## 6. 交接结束检查

结束对话前，确保 `STATE.md` 已更新：当前 Stage、活跃 Job、刚完成的 Run、待用户拍板的对比项（附上 `figures/compare/<stage>/` 路径）与下一步建议。
