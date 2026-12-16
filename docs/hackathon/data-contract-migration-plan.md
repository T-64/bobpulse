# 数据结构迁移计划：v1 → DATA_CONTRACT v2

## 顶层概述

**目标**：将 `data/latest.json`（及 `data/history/` 下的快照）从 v1 结构重写为符合 `docs/DATA_CONTRACT.md` v2 规范的结构。
**范围**：数据文件结构 + 生成管线脚本（`src/make_latest.py`）。  
**不涉及**：前端代码、Bob insight 生成（pipeline 结果中 brief/insight 先为 null）。

---

## 差异速览

| 维度 | v1（现有） | v2（contract 要求） |
|---|---|---|
| schema_version | 无 | `2` |
| 时间窗 | `window_days: 7` 整数 | `window: { days: [8个日期], cur, baseline }` |
| algo 元数据 | 无 | `algo: { version, baseline_days, sigma_floor, rising_z, low_sample, weights }` |
| sources | 对象，含原始抓取全量 | 数组，每项只含元数据（id/name/axis/access/unit/ok） |
| 核心数据 | `momentum[]` + `package_rankings[]` | `entities[]`，每实体一条 |
| signals | 单值聚合 | 每源含 8 天序列 `series[]` + `cur` |
| derived | 碎片化在两个顶层数组 | 每实体内含完整 z/change/low_sample/substance_z/hype_z/convergence/momentum/rising/state |
| evidence | 无 | 每实体每源最多 3 条当天文章 |
| boards | 无 | 顶层板块分组数组 |
| brief | 无 | 顶层 Bob 每日简报（可为 null） |
| insight | 无 | 每实体 Bob 解读（可为 null） |
| hn 源 | 用 qbitai 替代 | contract 定义的是 hn；需确认 qbitai 是否映射为 hn |
| history 命名 | `daily-YYYY-MM-DD.json` | `YYYY-MM-DD.json` |

---

## 子任务

### 子任务 1：确认实体列表与 hn/qbitai 源映射

**意图**：在改数据之前，明确 entities 是哪些关键词、qbitai 是否等价于 hn 源。

**Expected Outcomes**
- 有一份确认后的实体 ID 列表（例如：langgraph, mcp, crewai, pydantic-ai, openai-agents, smolagents, autogen-agentchat, agentscope, phidata, llama-index）
- 明确 qbitai 的处置方式：作为第 4 源保留（命名为 `hn` 还是新增 `qbitai`），或不纳入 contract

**Todo List**
- [ ] 阅读 `src/pipeline/` 或其他管线代码，查看 qbitai 的抓取逻辑和用途
- [ ] 对照 contract 中 sources 表格（arxiv/github/pypi/hn），判断 qbitai 是否等价于 hn（情绪/热度信号）
- [ ] 确认并记录最终实体列表（从 `sources.pypi.packages` 和 `momentum` 中可推导出来）

**Relevant Context**
- `data/latest.json` 中 `sources.pypi.packages` 包含 10 个包：mcp, langgraph, openai-agents, crewai, smolagents, autogen-agentchat, pydantic-ai, agentscope, phidata, llama-index
- `data/latest.json` 中 `momentum[0].topic` 只有 `agentic-ai`（聚合级别），不是每实体
- Contract 中 sources 表格 hn 源含义：HackerNews 标题命中，热度信号；qbitai 是中文科技媒体，角色类似

**Status**: [ ] pending

---

### 子任务 2：重构 `src/make_latest.py` 管线输出为 v2 结构

**意图**：修改（或新建）数据生成脚本，使其输出符合 contract v2 的 `latest.json`。

**Expected Outcomes**
- 脚本运行后生成的 `latest.json` 通过 contract v2 结构校验
- 顶层含 `schema_version: 2`、`window`、`algo`、`sources`（数组）、`boards`、`brief: null`、`entities`
- 每个 entity 含 `signals`（8 天 series + cur）、`evidence`（≤3 条）、`derived`（完整算法结果）、`insight: null`

**Todo List**
- [ ] 读取当前 `src/make_latest.py`（如存在）的完整逻辑
- [ ] 新增 `window` 对象生成逻辑：计算 8 个 UTC 自然日（cur = 昨天，baseline = 前 7 天）
- [ ] 改 `sources` 为数组格式，每项只含元数据（原始数据移入 entities）
- [ ] 新增 `algo` 对象（硬编码 v0.2 参数）
- [ ] 新增 `boards` 初始定义（至少 frameworks/agents 两个默认板块）
- [ ] 重构每实体生成逻辑：从各源的原始数据中提取 8 天 series，计算 z/change/convergence/momentum/state
- [ ] 新增 `evidence` 提取（每源当天 ≤3 条，含 title/url/date）
- [ ] `brief` 和 `entities[].insight` 初始化为 null（由后续 bob run 步骤填充）

**Relevant Context**
- Contract §1 时间窗：8 个 UTC 自然日，最后一天为 cur（昨天）
- Contract §3 算法：z = (cur − baseline均值) / max(baseline标准差, 1)；sigmoid 权重见 algo.weights
- Contract §2 源格式示例：`{ "id": "arxiv", "name": "arXiv API", "axis": "substance", "access": "official API", "unit": "papers", "ok": true }`
- 现有管线位置：`src/` 目录（git status 显示 `src/pipeline/` 未追踪）

**Status**: [ ] pending

---

### 子任务 3：重写 `data/latest.json` 为 v2 结构（基于现有数据）

**意图**：用现有已抓取的数据，手动/脚本生成一份符合 v2 contract 的 `latest.json`，让前端可立即使用。

**Expected Outcomes**
- `data/latest.json` 顶层字段与 contract v2 完全一致
- 所有实体（至少覆盖现有 pypi packages 中的 10 个）都有 `signals/derived/evidence`
- `brief` 和 `insight` 均为 null（待 bob run 步骤补充）

**Todo List**
- [ ] 从现有 `sources.pypi.packages` 提取每个包的下载量数据，构建 series（当前只有单周值，series 可用占位或全填当前值）
- [ ] 对每个实体用 contract 算法计算 derived 字段
- [ ] 从 `sources.arxiv.papers` 提取与各实体相关的 evidence 条目
- [ ] 从 `sources.github.top_repos` 提取各实体的 github evidence
- [ ] 从 `sources.qbitai.articles` 提取 hn evidence（映射到 hn 或保留 qbitai 键）
- [ ] 组装 boards 初始定义
- [ ] 写入 `data/latest.json`，同时备份当前 latest.json 为 `data/history/2026-12-10.json`（去掉 `daily-` 前缀）

**Relevant Context**
- 注意：现有 pypi 数据在 `sources.pypi.packages.<name>`，每个包含多日下载数据
- series 需要 8 个元素（按 window.days 顺序）；如果历史数据不足 8 天，需要查看 pypi 的 `/overall` 返回格式
- `data/history/daily-2026-12-10.json` 与 latest.json 内容相同，可作为备份

**Status**: [ ] pending

---

### 子任务 4：更新 history 文件命名规范

**意图**：将历史文件命名从 `daily-YYYY-MM-DD.json` 改为 `YYYY-MM-DD.json`，符合 contract §0 中的说明。

**Expected Outcomes**
- `data/history/` 下文件命名格式为 `YYYY-MM-DD.json`，不带 `daily-` 前缀
- 管线脚本中的命名逻辑同步更新

**Todo List**
- [ ] 重命名 `data/history/daily-2026-12-10.json` → `data/history/2026-12-10.json`
- [ ] 在管线脚本中找到历史文件写入路径，更新命名格式

**Relevant Context**
- Contract §0：`data/history/YYYY-MM-DD.json`

**Status**: [ ] pending

---

## 实施顺序

```
子任务 1（确认实体 & 源映射）
      ↓
子任务 2（改管线脚本）  ←─ 并行 ─→  子任务 3（重写当前 latest.json）
      ↓
子任务 4（history 命名）
```

## 未解决问题（实施前需人工确认）

1. **qbitai vs hn**：`qbitai`（量子位）是否作为 contract 中 `hn` 的替代源？还是新增第 5 源？命名用 `hn` 还是 `qbitai`？
2. **series 历史数据**：现有 latest.json 中各源数据是否包含 8 天序列？pypi `/overall` 返回 180 天，github 和 arxiv 只有当天抓取；是否允许历史 series 用 0 占位？
3. **实体范围**：contract 举例是 framework 类（langgraph, mem0 等），现有数据是 10 个 pypi 包。是否需要扩充实体（如 agent-memory 等细分方向）？
