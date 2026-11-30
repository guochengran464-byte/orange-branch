# 🍊 orange-branch

**Git-native, Agent-first 的极简生信科研项目框架（v0.1）**

面向 **scRNA-seq / scATAC-seq / 长读长测序（ONT / PacBio）/ 空间转录组 / 多组学** 等各类生信长周期分析，专为**跨对话续跑 + 多 Agent 并行探索**设计。

零重型数据库依赖，不侵入你的 R / Python / Shell 分析代码，用最轻量的约定解决五个高频痛点：

1. **换新对话秒接手**：3 文件冷启动（`AGENTS.md` + `STATE.md` + `catalog.yaml`），新 Agent 10 秒对齐当前进度、主线版本、在跑 Job 与已淘汰路线。
2. **Stage 一眼看懂在跑什么**：强制 `NN_<明确动作>` 语义命名（如 `01_qc_preprocess`、`02_peak_calling`、`02_longread_align`），统一 `DECISION.md` + `<run_id>/` 结构，同时覆盖线性调参（`v1`/`v2`）与多方法对比（`harmony`/`cca`/`scvi`）。
3. **两道闸门（Git 隔离 + `canonical/` 软链晋级）**：多 Agent 在独立 Git 分支 / `git worktree` 中并行开发，跑崩/半成品不合入 `main`；有效实验合入 `main` 存档，仅胜出方案晋级至 `canonical/`。
4. **集中软链看图（`figures/`）**：和 `canonical/` 一样，用相对软链把图集中到 `figures/canonical/`（主线汇报直接看）与 `figures/compare/<stage>/`（多方法翻图对比），零拷贝且绝不拿错旧版图。
5. **大文件零拷贝防炸仓**：大体积 `.h5ad` / `.rds` / `.bam` / `.fastq.gz` 留在只读对象池（`.data_store/` 或共享存储），仓库内只追踪**软链接 + 元数据槽位 + `pre-commit` 硬拦截**。

---

## 项目长什么样？

```text
my_bio_project/
├── AGENTS.md                   # 【冷启动 ①】规矩、冷启动步骤、命名与合入规则
├── STATE.md                    # 【冷启动 ②】当前 Stage、在跑 Job、下一步待办
├── catalog.yaml                # 【冷启动 ③】canonical 软链清单 + 内部槽位/加工状态
├── .githooks/pre-commit        # 拦截非软链大文件（.h5ad/.rds/.bam 或 >20MB）+ 软链体检
│
├── canonical/                  # 【主线数据区】各 Stage 唯一胜出产物软链，下游只读这里
│   ├── 01_qc_preprocess.h5ad   -> ../.data_store/01_qc_preprocess/v2/adata.h5ad
│   └── 02_batch_integration.h5ad -> ../.data_store/02_batch_integration/harmony/adata.h5ad
│
├── figures/                    # 【集中看图区】全都是相对软链，零拷贝！
│   ├── canonical/              # 各 Stage 当前胜出版本的核心图（汇报/写文章直接看这里）
│   │   ├── 01_qc_preprocess__qc_violin.svg
│   │   └── 02_batch_integration__umap_batch.svg
│   └── compare/                # 同一 Stage 多版本/多方法对比图（方向键快速翻图评审）
│       └── 02_batch_integration/
│           ├── harmony__umap_batch.svg
│           ├── cca__umap_batch.svg
│           └── scvi__umap_batch.svg
│
└── stages/                     # 强制 NN_<明确动作> 命名，按组学自由定制
    ├── 01_qc_preprocess/       # 线性迭代：v1 -> v2
    │   ├── DECISION.md
    │   ├── v1/                 # config.yaml + run.py + metrics.json + outputs/
    │   └── v2/
    └── 02_batch_integration/   # 多方法对比：harmony / cca / scvi
        ├── DECISION.md
        ├── harmony/            # active
        ├── cca/                # rejected
        └── scvi/               # rejected
```

---

## 快速开始（30 秒初始化一个新项目）

```bash
# 1. 初始化一个新的生信项目（自动建好模板、Git 仓库、pre-commit 钩子与 .data_store）
./scripts/init-project.sh /path/to/my-bio-project

# 或指定外部共享存储池路径（如集群共享盘）
./scripts/init-project.sh /path/to/my-bio-project --data-store /data/shared/my-bio-project
```

---

## 仓库内容导航

- [`SPEC.md`](SPEC.md)：v0.1 极简规范全文（多组学 Stage 命名约定、两道闸门、`figures/` 软链看图、`resolved_run` 血缘防呆）
- [`scripts/init-project.sh`](scripts/init-project.sh)：零依赖项目初始化脚本
- [`scripts/pre-commit`](scripts/pre-commit)：防大文件误提交 & `canonical/`/`figures/` 软链体检 Git Hook
- [`templates/bio-project/`](templates/bio-project/)：可直接复用的极简项目模板
- [`SKILL.md`](SKILL.md)：通用 Agent Skill（可直接把整个 `orange-branch/` 目录安装到 skills 目录）
- [`agents/openai.yaml`](agents/openai.yaml)：Skill 界面元数据
- [`examples/scanpy-pbmc/`](examples/scanpy-pbmc/)：完整单细胞示例（含 `v1/v2`、`harmony/cca/scvi`、`canonical/` 与 `figures/` 真实软链）

---

## License

MIT
