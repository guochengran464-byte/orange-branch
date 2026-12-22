---
name: orange-branch
description: "Operate an orange-branch v2 bioinformatics workspace across long-running conversations and parallel agents (scRNA, scATAC, long-read, spatial, multi-omics): O(1) bounded cold start (Hot Snapshot + Cold Archive), progressive catalog loading, self-explanatory stage naming, Git branch/worktree isolation, two-gate merge & canonical/figures symlink promotion, and resolved_run lineage checks."
metadata:
  version: "2.0.0"
---

# orange-branch v2 · Agent 操作规范

用于在长周期多组学生信分析（scRNA / scATAC / 长读长 / 空间 / 多组学）中实现 **O(1) 恒定冷启动开销**、**跨对话秒接手**、**多 Agent 并行探索零冲突**与**集中软链看图**。

本 skill 自带完整规范、脚手架与体检工具：
- 详细规范：[SPEC.md](SPEC.md)
- 新项目初始化：[scripts/init-project.sh](scripts/init-project.sh)（搭配模板 [templates/bio-project/](templates/bio-project/)）
- Git 防呆钩子：[scripts/pre-commit](scripts/pre-commit)（大文件拦截 + 软链体检 + 冷启动体积红线）
- 冷启动预算体检：[scripts/check-budget.py](scripts/check-budget.py)
- 主线账本按需查询：[scripts/query-catalog.py](scripts/query-catalog.py)
- 单细胞参考示例：[examples/scanpy-pbmc/](examples/scanpy-pbmc/)

---

## 1. 两段式 O(1) 冷启动（新对话必做）

无论项目进行到 Stage 03 还是 Stage 100，严禁全盘递归目录、整本读取历史日志，或直接加载大体积 `.h5ad` / `.rds` / `.bam`。按两段式加载，把冷启动固定控制在 **≤ 3.5k tokens**：

### Step 0 · 必读热窗口（仅 2 个固定大小文件）
1. `AGENTS.md`（静态规则、存储池路径、体积红线与操作边界；≤ 80 行）
2. `STATE.md`（原位覆写的热快照：在跑 Job、当前焦点、待拍板事项、大阶段里程碑速览；≤ 100 行）

### Step 1 · 按本次任务定向加载
看清用户本轮目标后，**仅按需读取**：
- `catalog.yaml` 中与当前任务相关的 `active` 上游条目（小项目可直接读；条目较多时用 `python3 scripts/query-catalog.py --active` 或按 Stage 名定向提取）；
- 目标阶段的 `stages/<stage>/DECISION.md` 与当前 `<run_id>/config.yaml`、`metrics.json`；
- 仅在需要追查早期试错细节时，才 `grep` 或定向读取 `docs/HISTORY.md`（**冷启动默认禁止通读**）。

---

## 2. 冷启动体积红线与滚动归档（v2 核心铁律）

| 文件 | 角色 | 推荐预算 | 硬红线（pre-commit 拦截） | 维护方式 |
|---|---|---:|---:|---|
| `AGENTS.md` | 静态协议 | ≤ 60 行 / ≤ 4 KB | 80 行 / 6 KB | 仅写不变规则；**禁止**写入动态 Stage 进展、对比表或 Job |
| `STATE.md` | 热快照 | ≤ 80 行 / ≤ 5 KB | 120 行 / 8 KB | **原位覆写（Overwrite-in-place）**，严禁只增不减追加流水账 |
| `catalog.yaml` | 主线账本 | ≤ 150 行 / ≤ 8 KB | 200 行 / 12 KB（警告） | 不写冗长 `figures:` 列表（`figures/canonical/` 即真源）；淘汰项标 `superseded` 或归档 |
| `docs/HISTORY.md` | 冷归档 | 不限 | 不拦截 | 已结案 Stage 交接、已取消/失败旧 Job 排查记录滚入此处 |

**交接归档规则**：
- Job 验收结束或取消后，立刻从 `STATE.md` 的 `Active / Running Jobs` 移出，一行摘要迁入 `docs/HISTORY.md`（详细参数/指标留在对应 `stages/<stage>/DECISION.md` 与 `metrics.json`）。
- 阶段结案晋级后，将 `Current Focus` 中的旧焦点替换为新焦点，仅在 `Milestone Summary` 留 1 行折叠索引。
- 每次提交前若触发 `.githooks/pre-commit` 体积拦截，必须先滚动归档，禁止通过追加段落绕过。

---

## 3. Stage 命名红线（一眼看懂在跑什么）

新建 Stage 必须采用 **`NN_<明确动作>`**（如 `01_qc_preprocess`、`02_batch_integration`、`02_peak_calling`、`02_longread_align`、`03_sv_calling`）。**严禁**使用 `01_step1`、`02_analysis`、`03_output` 等模糊命名。

---

## 4. 发起新实验（单线程调参 or 多 Agent 并行）

每个 Stage 统一采用 `stages/<stage>/<run_id>/` 结构（调参用 `v1`/`v2`，多方法对比用 `harmony`/`cca`/`scvi` 或 `minimap2`/`pbmm2`）：

1. **绝不覆盖历史**：新建 `stages/<stage>/<run_id>/`，配齐 `config.yaml`、`run.*`（`.py`/`.R`/`.sh`）、`metrics.json`、`outputs/`。
2. **血缘锁死**：在 `config.yaml` 中写明 `input.ref`（如 `canonical/01_qc_preprocess.h5ad`）、解析出的真实上游版本 `input.resolved_run`（如 `01_qc_preprocess/v2`），以及实际读取的槽位/格式 `input.slots`。
3. **检查上游过期**：若发现既有 Run 的 `resolved_run` 与当前 `catalog.yaml` 不一致，必须明确提醒用户，不得静默混用。
4. **并行隔离**：多 Agent 同阶段试不同方法时，各自开独立 Git 分支 / `git worktree`（`exp/<stage>-<run_id>`）。Worker 分支**只能写自己的 `stages/<stage>/<run_id>/` 和 `.data_store/<stage>/<run_id>/`**，禁止修改 `canonical/`、`figures/canonical/`、`catalog.yaml`、`STATE.md` 或 `docs/HISTORY.md`。
5. **大文件走只读池 + 软链**：大二进制产物写入 `.data_store/<stage>/<run_id>/` 后执行 `chmod a-w` 锁只读，只在 `outputs/` 中提交相对软链。

---

## 5. 运行与长任务监控

- 提交远程/后台 Job 前，先更新本 Run 的 `metrics.json`（`job.backend`、`job.job_id`、`job.log`、`status.compute: "running"`）并原位更新 `STATE.md` 的 `Active / Running Jobs` 表。
- 断线或新对话接手时，先核查原 `job_id` 状态；未确认旧 Job 终止前禁止盲目重投。
- 脚本退出码为 0 只写 `compute: "succeeded"`；`qc` 须基于真实指标与图表评估；`decision` 须在对比或用户确认后才能置为 `active` 或 `rejected`。

---

## 6. 两道闸门与集中看图同步（`canonical/` + `figures/`）

1. **第一道闸门（Git Merge + 对比图汇聚）**：
   - 跑崩、报错、半成品分支**不合入 `main`**，留在原分支排查或丢弃。
   - 完整跑通的有效实验分支合并进 `main`（因各自独立 `<run_id>/` 目录，天然无冲突），并将需要横向评审的关键图以相对软链形式挂入 `figures/compare/<stage>/<run_id>__<plot>.<ext>`。
2. **第二道闸门（Promote to Canonical）**：
   - 横向对比完成后，仅胜出方案在 `main` 上晋级：
     - 更新 `canonical/<stage>.<ext>` 数据软链指向胜出大文件；
     - 同步更新 `figures/canonical/<stage>__<plot>.<ext>` 软链指向胜出 Run 的核心图（并清理该 Stage 已被取代版本的旧主线图软链）；
     - 更新 `catalog.yaml` 对应条目（`resolved_run`、`target`、`status: active`、`summary`、`key_slots`、`parents`；**无需**冗余抄录大段 `figures:` 路径，因为 `figures/canonical/` 已是真源）；
     - 更新 `stages/<stage>/DECISION.md`（写清胜出方案、指标对比表、落选方案的淘汰原因）；
     - 胜出 Run 的 `metrics.json` 置 `decision: "active"`，落选 Run 置 `decision: "rejected"`；
     - **原位更新** `STATE.md`，把已结案过程滚入 `docs/HISTORY.md`，提交一次清晰 commit（如 `promote(02_batch_integration): select harmony over cca and scvi`）。

---

## 7. 交接结束检查（收尾 4 问）

结束对话前确认：
1. `STATE.md` 是否已**原位更新**（而非末尾追加）且保持在 **≤ 100 行 / ≤ 6 KB**？
2. 已结束/已取消的旧 Job 是否已从 `Active / Running Jobs` 移出并归档到 `docs/HISTORY.md`？
3. 待用户拍板的对比项是否已挂入 `figures/compare/<stage>/` 并在 `STATE.md` 的 `Pending Decisions` 写明路径？
4. 若为旧版 v0.1 工作区出现膨胀，可按 [SPEC.md §6](SPEC.md) 的 4 步迁移清单一次性瘦身至 v2。
