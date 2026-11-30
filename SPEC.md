# orange-branch Specification (v0.1)

本规范定义一个**极简、零数据库依赖、跨组学通用、Git 原生**的生信科研工作区标准，核心服务于：
1. **跨对话长任务**：分析跨越多次 AI 对话，新对话能快速准确接手。
2. **多 Agent 并行探索**：同一阶段并行尝试多种方法或参数，互不冲突、择优晋级、失败留痕。
3. **多组学适配**：同一套骨架直接适配 scRNA-seq、scATAC-seq、长读长测序、空间转录组、Bulk RNA-seq 等不同分析任务。

---

## 1. 六条核心公理

1. **Stage 自解释命名（`NN_<明确动作>`）**：
   - `stages/` 下的每个子目录必须采用 **`两位数字序号 + 明确英文动作/目标`**，看目录名就能直接知道里面在跑什么。
   - **禁止**使用 `01_step1`、`02_analysis`、`03_result` 这类空泛名字。
   - 不同组学的典型命名示例：
     | 组学 / 任务类型 | 典型 Stage 目录命名 |
     |---|---|
     | **scRNA-seq** | `01_qc_preprocess` → `02_batch_integration` → `03_cluster_annotate` → `04_deg_enrichment` |
     | **scATAC-seq** | `01_fragment_qc` → `02_peak_calling` → `03_lsi_integration` → `04_motif_chromvar` |
     | **长读长（ONT / PacBio）** | `01_read_qc_trim` → `02_longread_align` → `03_isoform_quant`（或 `03_sv_calling`）→ `04_diff_splicing` |
     | **空间转录组** | `01_spot_qc` → `02_spatial_domain` → `03_celltype_deconv` → `04_cell_comm` |

2. **统一 Stage 结构**：
   - 不区分“直通目录”和“对比目录”。每个 Stage 均由 `DECISION.md` + 若干自包含 `<run_id>/` 目录组成（线性迭代用 `v1`、`v2`，多方法对比用 `harmony`、`cca`、`scvi` 或 `minimap2`、`pbmm2`）。

3. **两道闸门（Git 合并 ≠ 科学晋级）**：
   - **第一道闸门（Git Merge）**：跑崩、半成品、临时调试留在实验分支 `exp/<stage>-<run>`，**不合入 `main`**；完整跑通的有效实验合并进 `main` 的 `stages/<stage>/<run_id>/` 存档（零冲突，无需切分支即可直接看图和参数）。
   - **第二道闸门（Canonical Promote）**：只有通过 QC 与科学验收的胜出 Run，才能把数据软链挂入 `canonical/`、把核心图软链挂入 `figures/canonical/`，并登记到 `catalog.yaml`。落选 Run 标为 `rejected`，保留证据但禁止下游引用。

4. **集中软链看图（`figures/`，与 `canonical/` 对齐）**：
   - 所有原始图片仍产出于各自 `stages/<stage>/<run_id>/outputs/`（保证每个 Run 自包含）；
   - 同时通过**相对软链接**集中映射到根目录 `figures/`，分为两个子目录：
     - **`figures/canonical/`**：仅链接每个 Stage **当前胜出（`active`）版本**的核心图，统一命名为 `<stage>__<plot_name>.<ext>`（如 `02_batch_integration__umap_batch.png`）。按序号自然排好，汇报/写文章直接打开这一层，绝不会误拿淘汰方案或旧版 `v1` 的图。
     - **`figures/compare/<stage>/`**：链接同一 Stage 下多个候选 Run 的对比图，统一命名为 `<run_id>__<plot_name>.<ext>`（如 `harmony__umap_batch.png`、`cca__umap_batch.png`、`scvi__umap_batch.png`）。评审选方法时直接在一个文件夹里按左右方向键快速翻图对比。
   - **同步规则**：每次 Promote 切换 `canonical/` 数据软链时，必须同步更新 `figures/canonical/` 中该 Stage 的图软链，删掉已被取代版本的 `figures/canonical/<stage>__*` 旧软链。

5. **轻重分离 + 软链只读池**：
   - 大文件（`.h5ad`、`.rds`、`.bam`、`.fastq.gz`、`.vcf.gz` 等）写入 `.gitignore` 忽略的不可变对象池（默认 `.data_store/<stage>/<run_id>/`），落盘后 `chmod a-w` 锁只读。
   - Git 只存代码、配置、指标、轻量图、账本与软链接；`.githooks/pre-commit` 硬拦截非软链大文件误提交，并检查 `canonical/` 与 `figures/` 软链有效性。

6. **精确血缘防呆（`resolved_run` + `slots`）与三层状态分离**：
   - 下游从 `canonical/` 读取输入，但 `config.yaml` 必须锁死解析后的真实上游版本 `input.resolved_run`（如 `01_qc_preprocess/v2`）与实际读取的槽位 `input.slots`（或格式说明，如 `BAM (GRCh38)`、`layers/counts`）。
   - `metrics.json` 分离记录 `compute`（`not_started/running/succeeded/failed`）、`qc`（`not_started/pass/fail`）、`decision`（`pending/active/rejected`）。**`exit 0` 不等于 QC 通过或科学晋级。**

---

## 2. 最小文件契约

### 2.1 根目录 3 件套（Agent 冷启动入口）

新对话启动时，Agent **只先读这 3 个文件**，禁止默认全盘递归或直接加载大对象：

1. **`AGENTS.md`**：目录映射、Stage 命名约定、硬规则、冷启动与分支晋级协议。
2. **`STATE.md`**：当前所处 Stage、活跃实验/集群 Job、上次交接摘要、下一步待办。
3. **`catalog.yaml`**：`canonical/` 中每个主线软链的唯一语义账本（含 `resolved_run`、`target`、`slots`、`figures`、`parents`）。

### 2.2 Stage 决策卡（`stages/<stage>/DECISION.md`）

记录本 Stage 当前 `active` 版本、所有有效 Run 的横向对比表、对应看图路径（`figures/compare/<stage>/`），以及**淘汰原因（Dead-ends）**。

### 2.3 Run 四件套（`stages/<stage>/<run_id>/`）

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
   - **禁止**在 Worker 分支修改 `canonical/`、`figures/canonical/`、`catalog.yaml`、`STATE.md`。
3. **两道闸门回收**：
   - 跑崩/半成品分支不合入 `main`；
   - 有效跑通分支合入 `main`（零冲突），并将待对比图软链进 `figures/compare/<stage>/`；
   - 拍板晋级时在 `main` 上一次性更新：`canonical/` 软链 + `figures/canonical/` 软链 + `catalog.yaml` + `DECISION.md` + `STATE.md` + 各 Run 的 `metrics.json` 决策位，提交一次清晰 commit（如 `promote(02_batch_integration): select harmony over cca and scvi`）。

---

## 4. 长任务与集群 Job 防重投约定

提交远程/后台长任务前，先在 `metrics.json` 记录 `job.backend`、`job.job_id`、`job.log` 与 `compute: "running"`，并登记到 `STATE.md`。断线恢复或新对话接手时先查原 `job_id`，未确认结束前禁止盲目重投。
