# latest.json 数据契约 v2（定稿）

> 2026-12-10 定。前端只读 `data/latest.json`；管线每天写它，同时存一份 `data/history/YYYY-MM-DD.json`。
> 参考实现：`src/make_latest.py`。真实样例：`docs/examples/latest.example.json`。
> v1（cur/prev 两天对比）作废，原因：24 小时的数字太小，growth 基本是噪声。

## 0. 分层原则
| 层 | 字段 | 规则 |
| --- | --- | --- |
| 原始观测 | `signals`、`evidence` | 只增不改；改了就升 `schema_version` |
| 算法结果 | `derived` | 含义由 `algo.version` 决定。改算法只升 `algo.version`，前端不用改 |
| Bob 解读 | `brief`、`entities[].insight` | 由 `bob run` 生成，可能为 null；页面上标注"由 IBM Bob 生成" |
| 板块 | `boards` | 分组是数据，不写死在前端；`custom: true` 是用户自定义的板块 |
| 前端 | — | **不做任何计算**，只显示 `derived` 和原始数字 |

### 为什么这样定
1. **原始层和算法层分开**：算法以后还会调，有了版本号，前端和历史快照都不会坏。
2. **原始层存 8 天的序列**：基线、z、熵全部从序列里算出来，以后换算法不用重新拉数据。
3. **Bob 那一层单独存、允许为 null**：Bob 是 agent，可能慢、可能失败。数字管线不依赖它，Bob 没跑成功时页面照常显示。
6. **Bob 核验、不打分**：分数由公式算，可以复现，一句话讲得清；Bob 读证据网页，判断这次升温是真信号还是撞词（`verdict`）。统计负责发现信号，agent 负责核验信号。
4. **板块写在数据里**：赛题说的是 "your field"，每个开发者关心的领域不一样。板块写在数据里，"导入我自己的领域"就只是多一条 board，前端不用改。
5. **前端零计算**：分数只有一个出处，演示时前后端不会对不上。

## 1. 时间窗
- `window.days`：8 个 UTC 自然日，从旧到新排。最后一天就是 `window.cur`（昨天，最近一个完整的 UTC 日）。
- `window.baseline`：前 7 天，用作基线。
- 用自然日而不是滚动 24 小时，是因为 PyPI 只按天出数，而且滞后 1 天。

## 2. 顶层
```jsonc
{
  "schema_version": 2,
  "generated_at": "2026-12-10T15:02:11+00:00",
  "window": { "days": ["2026-12-02", "…", "2026-12-09"], "cur": "2026-12-09", "baseline": ["2026-12-02", "2026-12-08"] },
  "algo": { "version": "0.2", "baseline_days": 7, "sigma_floor": 1.0, "rising_z": 1.0, "low_sample": 3,
            "weights": { "arxiv": 0.25, "github": 0.30, "pypi": 0.20, "hn": 0.15, "qbitai": 0.10 } },
  "sources": [
    { "id": "arxiv",  "name": "arXiv API",              "axis": "substance", "access": "official API",        "unit": "papers",   "ok": true },
    { "id": "github", "name": "GitHub Search API",       "axis": "substance", "access": "official API",        "unit": "new repos","ok": true },
    { "id": "pypi",   "name": "PyPI Stats",              "axis": "substance", "access": "official API",        "unit": "downloads","ok": true },
    { "id": "hn",     "name": "Hacker News (Algolia)",   "axis": "hype",      "access": "official API",        "unit": "stories",  "ok": true },
    { "id": "qbitai", "name": "量子位 (QbitAI)",          "axis": "hype",      "access": "WordPress REST API", "unit": "articles", "ok": true }
  ],
  "boards": [
    { "id": "frameworks", "name": "Frameworks & SDKs", "custom": false, "entity_ids": ["langgraph", "…"] },
    { "id": "my-memory", "name": "My field: Agent Memory", "custom": true,
      "seed": "I build long-term memory for LLM agents.",            // 用户用一句话描述自己的领域
      "entity_ids": ["agent-memory", "mem0", "graphiti"],
      "feeds": [ { "name": "mem0 releases", "url": "https://github.com/mem0ai/mem0/releases.atom", "status": "not_fetched" } ] }
  ],
  "brief": { "text": "≤3 句", "by": "IBM Bob", "generated_at": "…" },   // 可能为 null
  "entities": [ /* 按 derived.momentum 降序 */ ]
}
```

## 3. Entity
```jsonc
{
  "id": "langgraph", "name": "LangGraph", "aliases": ["langgraph"], "pypi": "langgraph",
  "signals": {                                   // 原始层；不适用的源为 null
    "github": { "series": [301, 288, 310, 270, 255, 296, 300, 329], "cur": 329 }
  },
  "evidence": { "github": [ { "title": "…", "url": "…", "date": "2026-12-09", "stars": 16 } ] },  // 只取 cur 当天的，最多 3 条
  "derived": {
    "z":          { "arxiv": 0.0, "github": 1.4, "pypi": 0.6, "hn": 0.0, "qbitai": 0.3 },    // 每个源相对自己 7 天基线的标准分
    "change":     { "github": 0.12, "hn": null, "qbitai": 0.05 },                             // cur / 基线均值 − 1；小样本时为 null
    "low_sample": { "github": false, "hn": true, "qbitai": false },                            // cur + 基线均值 < 3
    "substance_z": 0.67,        // arxiv、github、pypi 三个源 z 的平均
    "hype_z": 0.15,             // hn 和 qbitai 的加权 z（各占 hype 权重之比）
    "convergence": 0.48,        // 0–1：上涨力量分布在几个源上（正 z 的归一化香农熵）
    "momentum": 61.2,           // 0–100：sigmoid(加权 z) × 100 × (0.65 + 0.35 × convergence)
    "rising": ["github"],       // z ≥ 1 的所有源（含 qbitai）
    "state": "building"         // breakout / building / buzz / steady
  },
  "insight": {                  // 可能为 null；Bob 只为非 steady 的实体写（最多 5 个）
    "verdict": "confirmed",     // confirmed：证据确实相关，升温可信；noise：多是撞词；null：没核验
    "summary": "一句话：今天为什么在动",
    "evidence_checked": [ { "url": "…", "relevant": false, "note": "只是标题里撞了词" } ],
    "by": "IBM Bob", "generated_at": "…"
  }
}
```

### 算法（algo 0.3，一句话版本；实现在 `src/scoring.py`）
每个实体只和自己过去 7 天比：`z = (昨天 − 7 天均值) / max(7 天标准差, 1)`。
- 实质（Substance）是论文、代码、下载三个源的 z 平均；热度（Hype）是 HN 的 z。
- 两者都 ≥ 1 时 `state` 为 `breakout`；只有实质 ≥ 1 为 `building`；只有热度 ≥ 1 为 `buzz`；都不到为 `steady`。
- 多个源同时上涨，`convergence` 就高，momentum 也跟着高；只有一个源在涨，momentum 就打折。
- **0.3 新增**：当天数据太少的源（`low_sample`）不参与投票：不算进实质、热度、权重、共振和 `rising`。这样一来，没有论文的日子不会把实质分拉到 0；HN 没有讨论时，`hype_z` 为 null，不是 0。
- 重算不用重新拉数据：`python src/scoring.py data/latest.json`。

## 4. 字段在前端怎么用
| 界面元素 | 读哪个字段 | 显示规则 |
| --- | --- | --- |
| 默认排序 | `entities` 的顺序（已按 momentum 排好） | 不需要前端排序 |
| 状态标签 | `derived.state` | 文字标签：全面升温 / 实质升温 / 讨论升温 / 平稳（措辞保持中性）。文案放在 `copy.js` |
| 动量分 | `derived.momentum` | 取整。**主数字**，最显眼 |
| 共振 | `derived.rising`、`derived.convergence` | 四个小格对应四个源，`rising` 里有的源点亮。点亮 ≥2 个时显示"共振" |
| 实质 / 热度 | `derived.substance_z`、`derived.hype_z` | 显示成 `+1.4σ`；≥1 用强调色 |
| 源格：数字 | `signals.<src>.cur` | 缩写，例如 `2.6M`、`329` |
| 源格：迷你走势 | `signals.<src>.series` | 8 个点的内联 SVG 折线，最后一个点高亮。不需要图表库 |
| 源格：涨跌 | `derived.change.<src>` | `+12%` / `−8%`；值为 null 或 `low_sample` 为 true 时只显示灰色数字 |
| 头条 | `entities[0]`，只在 `state ≠ steady` 时显示 | 例如"今日升温：LangGraph · 实质 +1.4σ" |
| 证据面板 | `evidence.<src>[]`、`aliases` | 标题原样显示（用 `textContent`），新标签页打开 |
| 页脚 | `sources[].{name,access,ok}`、`window.cur`、`window.baseline`、`generated_at`、`algo.version` | `ok=false` 的源标灰并写"沿用昨日"；写明"12-09 对比前 7 天均值（UTC）· 算法 0.3" |
| 板块分组 | `boards[]`，按顺序 | 每个板块一组，组内按 momentum 排序；同一个实体可以出现在多个板块里 |
| 自定义板块 | `boards[].custom`、`seed`、`feeds` | 显示"+ 我的领域"入口和导入 RSS 的输入框。本版只是界面演示：`feeds[].status` 为 `not_fetched` 时标"待接入" |
| 每日简报 | `brief.text` | 页面顶部，标注"IBM Bob 生成" |
| Bob 解读 | `insight.summary` | 证据面板最上方，一句话 |
| Bob 核验 | `insight.verdict`、`evidence_checked` | 动量分旁边：`confirmed` 显示"✓ Bob 核验 n/m 相关"，`noise` 显示"⚠ 可能是噪声"并把该行调淡；null 不显示。头条只能用 `confirmed` 的实体，没有就用 momentum 最高的非 noise 实体 |
| 证据真伪 | `insight.evidence_checked[].relevant` | Bob 判为不相关的证据显示删除线，或折叠起来 |
| 缺失 | 任何 null | 显示"—"，不能显示成 0；`brief`、`insight` 为 null 时整块不显示 |

## 4.1 每天的流水线
```bash
python src/make_latest.py data/latest.json          # 拉 4 个源、打分；brief/insight 为 null
bob run "$(cat prompts/bob_insights.md)"            # Bob 读证据网页，写 data/bob_insights.json
python src/merge_bob.py                             # 并入 latest.json；Bob 失败时跳过
```
Bob 只打开 `evidence` 里的链接（每个源最多 3 条，最多 5 个实体），并遵守 robots.txt（arxiv.org/abs 要求间隔 15 秒）。

## 5. 各源怎么数
| 源 | 每天的计数 | 调用方式 |
| --- | --- | --- |
| arxiv | 标题或摘要命中别名的论文数 | 一次批量拉 8 天内 agent 相关的全部论文，在本地匹配 |
| github | 名称、描述或 topics 命中别名、当天创建的仓库数 | 每个别名每天查一次（`created:<day>`），需要 `GITHUB_TOKEN`，请求间隔 ≥2.1 秒 |
| pypi | 当天下载量（`without_mirrors`） | `/overall` 一次拿到 180 天的数据 |
| hn | 标题命中别名的 story 数 | 每个别名查一次，拉 8 天的数据，在本地按天分桶；`typoTolerance=false`、`queryType=prefixNone`，只搜标题 |
| qbitai | 标题或摘要命中别名的量子位文章数 | WordPress REST API（`/wp-json/wp/v2/posts`）；一次拉 8 天内 Agentic AI 相关全部文章（本地关键词过滤），再在本地匹配实体别名按天分桶；`axis: hype`；请求间隔 ≥1.5 秒，遵守 robots.txt |
