# orange-branch Specification (v2.0)

本规范定义一个**极简、零数据库依赖、跨组学通用、Git 原生、冷启动 O(1) 恒定开销**的生信科研工作区标准，核心服务于：
1. **长周期 O(1) 跨对话接手**：即使项目推进到 30–100+ Stage，新对话冷启动仍固定控制在 **≤ 3.5k tokens**，杜绝上下文膨胀与旧状态污染（Context Rot）。
2. **多 Agent 并行探索**：同一阶段并行尝试多种方法或参数，互不冲突、择优晋级、失败留痕。
3. **多组学适配**：同一套骨架直接适配 scRNA-seq、scATAC-seq、长读长测序、空间转录组、Bulk RNA-seq 等不同分析任务。

---

## 1. 七条核心公理

1. **Stage 自解释命名（`NN_<明确动作>`）**：
   - `stages/` 下的每个子目录必须采用 **`两位数字序号 + 明确英文动作/目标`**，看目录名就能直接知道里面在跑什么。
   - **禁止**使用 `01_step1`、`02_analysis`、`03_result` 这类空泛名字。
   - 不同组学的典型命名示例：
     | 组学 / 任务类型 | 典型 Stage 目录命名 |
     |---|---|
     | **scRNA-seq** | `01_qc_preprocess` → `02_batch_integration` → `03_cluster_annotate` → `04_deg_enrichment` |
     | **scATAC-seq** | `01_fragment_qc` → `02_peak_calling` → `03_lsi_integration` → `04_motif_chromvar` |
     | **长读长（ONT / PacBio / CycloneSeq）** | `01_read_qc_trim` → `02_longread_align` → `03_isoform_quant`（或 `03_sv_calling`）→ `04_diff_splicing` |
     | **空间转录组** | `01_spot_qc` → `02_spatial_domain` → `03_celltype_deconv` → `04_cell_comm` |

2. **统一 Stage 结构**：
   - 不区分“直通目录”和“对比目录”。每个 Stage 均由 `DECISION.md` + 若干自包含 `<run_id>/` 目录组成（线性迭代用 `v1`、`v2`，多方法对比用 `harmony`、`cca`/`scvi` 或 `minimap2`/`pbmm2`）。

3. **两道闸门（Git 合并 ≠ 科学晋级）**：
   - **第一道闸门（Git Merge）**：跑崩、半成品、临时调试留在实验分支 `exp/<stage>-<run>`，**不合入 `main`**；完整跑通的有效实验合并进 `main` 的 `stages/<stage>/<run_id>/` 存档（零冲突，无需切分支即可直接看图和参数）。
   - **第二道闸门（Canonical Promote）**：只有通过 QC 与科学验收的胜出 Run，才能把数据软链挂入 `canonical/`、把核心图软链挂入 `figures/canonical/`，并登记到 `catalog.yaml`。落选 Run 标为 `rejected`，保留证据但禁止下游引用。

4. **集中软链看图（`figures/`，与 `canonical/` 对齐）**：
   - 所有原始图片仍产出于各自 `stages/<stage>/<run_id>/outputs/`（保证每个 Run 自包含）；
   - 同时通过**相对软链接**集中映射到根目录 `figures/`，分为两个子目录：
     - **`figures/canonical/`**：仅链接每个 Stage **当前胜出（`active`）版本**的核心图，统一命名为 `<stage>__<plot_name>.<ext>`（如 `02_batch_integration__umap_batch.png`）。**该目录本身就是主线图的实时真源**，无需在 `catalog.yaml` 中重复抄录冗长的图路径列表。
     - **`figures/compare/<stage>/`**：链接同一 Stage 下多个候选 Run 的对比图，统一命名为 `<run_id>__<plot_name>.<ext>`。评审选方法时直接在一个文件夹里按左右方向键快速翻图对比。
   - **同步规则**：每次 Promote 切换 `canonical/` 数据软链时，必须同步更新 `figures/canonical/` 中该 Stage 的图软链，删掉已被取代版本的 `figures/canonical/<stage>__*` 旧软链。

5. **轻重分离 + 软链只读池**：
   - 大文件（`.h5ad`、`.rds`、`.bam`、`.fastq.gz`、`.vcf.gz` 等）写入 `.gitignore` 忽略的不可变对象池（默认 `.data_store/<stage>/<run_id>/`），落盘后 `chmod a-w` 锁只读。
   - Git 只存代码、配置、指标、轻量图、账本与软链接；`.githooks/pre-commit` 硬拦截非软链大文件误提交，并检查 `canonical/` 与 `figures/` 软链有效性。

6. **精确血缘防呆（`resolved_run` + `slots`）与三层状态分离**：
   - 下游从 `canonical/` 读取输入，但 `config.yaml` 必须锁死解析后的真实上游版本 `input.resolved_run`（如 `01_qc_preprocess/v2`）与实际读取的槽位 `input.slots`（或格式说明，如 `BAM (GRCh38)`、`layers/counts`）。
   - `metrics.json` 分离记录 `compute`（`not_started/running/succeeded/failed`）、`qc`（`not_started/pass/fail`）、`decision`（`pending/active/rejected`）。**`exit 0` 不等于 QC 通过或科学晋级。**

7. **热冷分层与 O(1) 冷启动预算（v2 新增）**：
   - 长期项目中，如果 Agent 每次交接都向 `STATE.md` 追加段落、向 `AGENTS.md` 贴实验表格、向 `catalog.yaml` 堆砌历史图路径，冷启动开销会退化为 `O(N)` 线性爆炸（实测 35 个 Stage 可膨胀至 >100 KB / 30k+ tokens）。
   - v2 强制将入口文档分为**热层（固定上限、原位覆写）**与**冷层（只读归档、按需检索）**：
     - **热层**：`AGENTS.md`（纯静态规则）+ `STATE.md`（固定长度快照），每次新对话仅必读这 2 个文件；
     - **温层**：`catalog.yaml`（轻量化主线账本）+ 当前目标 `stages/<stage>/DECISION.md`，按本次任务定向读取；
     - **冷层**：`docs/HISTORY.md`（滚动历史交接归档）+ 过往 `stages/*/DECISION.md` + `docs/PLAN_*.md`，冷启动**默认不读**，仅追查历史时 `grep` 或定点查阅。
   - `.githooks/pre-commit` 内置冷启动预算守卫，超限时自动拦截并提示滚动归档。

---

## 2. 文件契约与体积预算

### 2.1 根目录热层 + 温层入口

| 文件 | 层级 | 推荐预算 | pre-commit 门限 | 职责与边界 |
|---|---|---:|---:|---|
| **`AGENTS.md`** | 热层（必读①） | ≤ 60 行 / ≤ 4 KB | **80 行 / 6 KB（拦截）** | 纯静态协议：目录映射、存储池、命名与闸门规则、体积红线。**严禁写入动态阶段状态、Job 号或候选方案表**。 |
| **`STATE.md`** | 热层（必读②） | ≤ 80 行 / ≤ 5 KB | **120 行 / 8 KB（拦截）** | **原位覆写**的当前快照：仅含元信息、`Active / Running Jobs`、`Current Focus & Pending Decisions`、`Milestone Summary` 四个区块。**严禁追加历史流水**。 |
| **`catalog.yaml`** | 温层（按需） | ≤ 150 行 / ≤ 8 KB | **200 行 / 12 KB（警告）** | `canonical/` 主线语义账本（`schema_version: 2`）。每条仅留核心字段（`symlink`、`resolved_run`、`target`、`status`、`summary`、`key_slots`、`parents`），不抄录冗长 `figures:` 列表。 |
| **`docs/HISTORY.md`** | 冷层（不预读） | 不限 | 不拦截 | 滚动归档池：承接从 `STATE.md` 移出的已结案 Stage 交接、已取消/失败旧 Job 排查记录与里程碑复盘。 |

### 2.2 两段式冷启动流程（Progressive Disclosure）

1. **Step 0（必读热窗口，固定 ~2k–3.5k tokens）**：顺序只读 `AGENTS.md` 和 `STATE.md`。
2. **Step 1（按任务定向加载，~1k–2k tokens）**：
   - 若本次任务需要上游数据契约，仅读取 `catalog.yaml` 中相关的 `status: active` 条目（当条目多于 ~8 个时，优先用 `scripts/query-catalog.py --active` 或 `--stage <name>` 提取，而非全量 `cat`）；
   - 定向读取目标 Stage 的 `stages/<stage>/DECISION.md` 与相关 `<run_id>/config.yaml`、`metrics.json`。
3. **禁止行为**：禁止冷启动默认执行全盘 `ls -R`、通读 `docs/HISTORY.md`、批量扫描所有历史 `DECISION.md` 或直接加载大二进制文件。

### 2.3 `catalog.yaml`（v2 轻量 Schema）

```yaml
schema_version: 2
project: my-bio-project
modality: scATAC-seq
data_store: .data_store

# 只登记主线（canonical/）产物；主线图以 figures/canonical/<stage>__* 为真源，无需在此重复列举。
# 已被取代的旧主线请改为 status: superseded，或归档至 docs/catalog_archive.yaml。
canonical:
  02_batch_integration:
    symlink: canonical/02_batch_integration.h5ad
    resolved_run: 02_batch_integration/harmony
    target: .data_store/02_batch_integration/harmony/adata.h5ad
    status: active
    summary: "Harmony 30 PCs (theta=2.0), selected over CCA/scVI"
    key_slots:
      obsm/X_pca_harmony: "30-dim corrected embedding"
      layers/counts: "raw integer UMI counts"
    parents: [01_qc_preprocess/v2]
```

### 2.4 Stage 决策卡（`stages/<stage>/DECISION.md`）

记录本 Stage 当前 `active` 版本、所有有效 Run 的横向对比表、对应看图路径（`figures/compare/<stage>/`），以及**淘汰原因（Dead-ends）**。历史详细证据沉在这里，绝不复制粘贴到 `STATE.md`。

### 2.5 Run 四件套（`stages/<stage>/<run_id>/`）

每个 `<run_id>/` 是自包含“实验胶囊”：
1. **`config.yaml`**：`stage`、`run_id`、`env`、`seed`、`input`（`ref` / `resolved_run` / `slots`）、`params`、`output_store`。
2. **`run.py`（或 `run.R` / `run.sh`）**：执行脚本，从 `config.yaml` 读取参数。
3. **`metrics.json`**：`updated_at`、`job`（`backend` / `job_id` / `log`）、`status`（`compute` / `qc` / `decision`）、`metrics`、`notes`。
4. **`outputs/`**：本 Run 的图、日志，以及指向 `.data_store/<stage>/<run_id>/` 大对象的软链。

---

## 3. 多 Agent Git 协作流程

1. **并行探索**：从 `main` 为每个候选方案开独立分支 / `git worktree`（`exp/<stage>-<run_id>`）。
2. **写入边界**：
   - Worker 分支**只写** `stages/<stage>/<run_id>/` 和 `.data_store/<stage>/<run_id>/`；
   - **禁止**在 Worker 分支修改 `canonical/`、`figures/canonical/`、`catalog.yaml`、`STATE.md` 或 `docs/HISTORY.md`。
3. **两道闸门回收**：
   - 跑崩/半成品分支不合入 `main`；
   - 有效跑通分支合入 `main`（零冲突），并将待对比图软链进 `figures/compare/<stage>/`；
   - 拍板晋级时在 `main` 上一次性更新：`canonical/` 软链 + `figures/canonical/` 软链 + `catalog.yaml` + `DECISION.md` + 原位更新 `STATE.md` + 滚动归档旧条目至 `docs/HISTORY.md` + 各 Run 的 `metrics.json` 决策位，提交一次清晰 commit（如 `promote(02_batch_integration): select harmony over cca and scvi`）。

---

## 4. 长任务与集群 Job 防重投约定

提交远程/后台长任务前，先在 `metrics.json` 记录 `job.backend`、`job.job_id`、`job.log` 与 `compute: "running"`，并原位登记到 `STATE.md` 的 `Active / Running Jobs` 表。断线恢复或新对话接手时先查原 `job_id`，未确认结束前禁止盲目重投。作业验收或取消后，立刻从 `STATE.md` 移出并在 `docs/HISTORY.md` 留痕。

---

## 5. 预提交守卫（`.githooks/pre-commit` v2）

v2 钩子同时执行三项自动体检：
1. **大文件与生信二进制拦截**：阻止非软链的 `.h5ad`/`.rds`/`.bam`/`.fastq.gz` 等及超过 `ORANGE_MAX_FILE_MB`（默认 20 MB）的普通文件进入 Git。
2. **软链有效性检查**：检查 `canonical/` 与 `figures/` 下的悬空软链（`ORANGE_STRICT_LINKS=1` 可改为硬拦截）。
3. **冷启动预算守卫（v2 新增）**：
   - `AGENTS.md` 超出 `ORANGE_MAX_AGENTS_LINES`（默认 80）或 `ORANGE_MAX_AGENTS_KB`（默认 6 KB）→ 拦截；
   - `STATE.md` 超出 `ORANGE_MAX_STATE_LINES`（默认 120）或 `ORANGE_MAX_STATE_KB`（默认 8 KB）→ 拦截；
   - `catalog.yaml` 超出 `ORANGE_WARN_CATALOG_LINES`（默认 200）或 `ORANGE_WARN_CATALOG_KB`（默认 12 KB）→ 警告提示瘦身或改用 `query-catalog.py`；
   - 可通过 `ORANGE_BUDGET_MODE=block|warn|off` 临时调整（默认 `block`）。

---

## 6. 从 v0.1 迁移到 v2.0（4 步无损瘦身清单）

对已膨胀的 v0.1 工作区，无需改动任何历史 `stages/`、`canonical/` 或 `.data_store/`，只需 4 步即可切换到 v2：

1. **剥离 `STATE.md` 历史**：将已结案 Stage 的旧交接块和已结束/取消的旧 Job 完整剪切至 `docs/HISTORY.md`，按 v2 模板原位重写精简版 `STATE.md`（控制在 ≤ 100 行）。
2. **清理 `AGENTS.md` 动态内容**：删除混入 `AGENTS.md` 的阶段状态表或候选方案对比表，补入 v2 两段式冷启动与体积红线说明。
3. **瘦身 `catalog.yaml`**：将 `schema_version` 升至 `2`，移除与 `figures/canonical/` 重复的冗长 `figures:` 路径列表，将已淘汰/过渡条目设为 `status: superseded` 或迁入 `docs/catalog_archive.yaml`。
4. **升级钩子并体检**：复制新版 `scripts/pre-commit` 覆盖 `.githooks/pre-commit`，运行 `python3 scripts/check-budget.py <workspace>` 确认冷启动落回 ≤ 3.5k tokens 后提交一次 `chore: migrate orange-branch workspace to v2`。
