# 🍊 orange-branch

**Git-native, Agent-first 的极简生信科研项目框架（v2.0）**

面向 **scRNA-seq / scATAC-seq / 长读长测序（ONT/PacBio/CycloneSeq）/ 空间转录组 / 多组学** 等各类生信长周期分析，专为**长周期恒定冷启动开销 + 跨对话续跑 + 多 Agent 并行探索**设计。

零重型数据库依赖，不侵入你的 R / Python / Shell 分析代码，用最轻量的约定解决六个高频痛点：

1. **O(1) 恒定冷启动（v2 核心升级）**：热冷分层（`AGENTS.md` + 原位覆写热快照 `STATE.md` + 冷归档 `docs/HISTORY.md`）配合两段式按需加载与 `pre-commit` 体积红线，无论做到 Stage 05 还是 Stage 100，新对话冷启动始终固定在 **≤ 3.5k tokens**，彻底解决长项目越跑越慢、上下文被历史账本撑爆的问题。
2. **Stage 一眼看懂在跑什么**：强制 `NN_<明确动作>` 语义命名（如 `01_qc_preprocess`、`02_peak_calling`、`02_longread_align`），统一 `DECISION.md` + `<run_id>/` 结构，同时覆盖线性调参（`v1`/`v2`）与多方法对比（`harmony`/`cca`/`scvi`）。
3. **两道闸门（Git 隔离 + `canonical/` 软链晋级）**：多 Agent 在独立 Git 分支 / `git worktree` 中并行开发，跑崩/半成品不合入 `main`；有效实验合入 `main` 存档，仅胜出方案晋级至 `canonical/`。
4. **集中软链看图（`figures/`）**：用相对软链把图集中到 `figures/canonical/`（主线汇报直接看，且本身即真源，不再在 `catalog.yaml` 里重复抄路径）与 `figures/compare/<stage>/`（多方法翻图对比），零拷贝且绝不拿错旧版图。
5. **大文件零拷贝防炸仓**：大体积 `.h5ad` / `.rds` / `.bam` / `.fastq.gz` 留在只读对象池（`.data_store/` 或共享存储），仓库内只追踪**软链接 + 元数据槽位 + `pre-commit` 硬拦截**。
6. **内置体检与按需查账脚本**：提供零依赖 `scripts/check-budget.py`（测算冷启动体积与估算 token）与 `scripts/query-catalog.py`（大项目按 `active` 或 Stage 名定向提取上游契约）。

---

## v0.1 → v2.0 核心变化

| 维度 | v0.1 | v2.0 |
|---|---|---|
| 冷启动模式 | 每次全量读 3 文件（无上限） | 两段式加载：Step 0 只读 `AGENTS.md` + `STATE.md`（≤ 3.5k tok），Step 1 按需查 `catalog.yaml` 与目标 `DECISION.md` |
| `STATE.md` 维护 | 易退化为只增不减编年史（O(N) 膨胀） | 强制**原位覆写热快照**（≤ 100 行），旧交接滚动归档至 `docs/HISTORY.md` |
| `catalog.yaml` | 含冗长 `figures:` 路径列表 | `schema_version: 2`，`figures/canonical/` 即真源，支持 `status: active/superseded` 与脚本按需检索 |
| `.githooks/pre-commit` | 大文件拦截 + 软链检查 | 新增 **冷启动体积红线守卫**（拦截超限的 `AGENTS.md` / `STATE.md`） |

---

## 项目长什么样？

```text
my_bio_project/
├── AGENTS.md                   # 【热层 ①】纯静态规则与体积红线（≤ 60 行）
├── STATE.md                    # 【热层 ②】原位覆写热快照：在跑 Job / 当前焦点 / 里程碑速览（≤ 80 行）
├── catalog.yaml                # 【温层】轻量主线账本（schema v2，按需查询）
├── docs/
│   └── HISTORY.md              # 【冷层】滚动历史归档（冷启动默认不读，追查历史时 grep）
├── .githooks/pre-commit        # 大文件拦截 + 软链体检 + 冷启动体积红线守卫
│
├── canonical/                  # 【主线数据区】各 Stage 唯一胜出产物软链，下游只读这里
│   ├── 01_qc_preprocess.h5ad   -> ../.data_store/01_qc_preprocess/v2/adata.h5ad
│   └── 02_batch_integration.h5ad -> ../.data_store/02_batch_integration/harmony/adata.h5ad
│
├── figures/                    # 【集中看图区】全都是相对软链，零拷贝且即真源！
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

## 快速开始（30 秒初始化 & 体检）

```bash
# 1. 初始化一个新的 v2 生信项目（自动建好模板、docs/HISTORY.md、Git 仓库与 v2 pre-commit 钩子）
./scripts/init-project.sh /path/to/my-bio-project

# 或指定外部共享存储池路径（如集群共享盘）
./scripts/init-project.sh /path/to/my-bio-project --data-store /data/shared/my-bio-project

# 2. 体检任意工作区的冷启动体积与估算 Token
python3 ./scripts/check-budget.py /path/to/my-bio-project

# 3. 按需查询 catalog.yaml（避免大项目整文件读入）
python3 ./scripts/query-catalog.py /path/to/my-bio-project/catalog.yaml --active
python3 ./scripts/query-catalog.py /path/to/my-bio-project/catalog.yaml --stage 02_batch_integration
```

---

## 仓库内容导航

- [`SPEC.md`](SPEC.md)：v2.0 规范全文（7 条公理、热冷分层预算、两段式冷启动、v0.1→v2.0 迁移指南）
- [`SKILL.md`](SKILL.md)：通用 Agent Skill（可直接把整个 `orange-branch/` 目录安装到 skills 目录）
- [`scripts/init-project.sh`](scripts/init-project.sh)：零依赖项目初始化脚本
- [`scripts/pre-commit`](scripts/pre-commit)：大文件拦截 + 软链体检 + 冷启动体积红线 Git Hook（v2）
- [`scripts/check-budget.py`](scripts/check-budget.py)：冷启动字节/行数/估算 Token 体检脚本（纯标准库）
- [`scripts/query-catalog.py`](scripts/query-catalog.py)：`catalog.yaml` 轻量按需检索脚本（纯标准库）
- [`templates/bio-project/`](templates/bio-project/)：v2 项目模板（含 `docs/HISTORY.md` 与原位快照版 `STATE.md`）
- [`agents/openai.yaml`](agents/openai.yaml)：Skill 界面元数据
- [`examples/scanpy-pbmc/`](examples/scanpy-pbmc/)：v2 单细胞完整示例（含 `docs/HISTORY.md`、`canonical/` 与 `figures/` 真实软链）

---

## License

MIT
