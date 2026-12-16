# BobPulse — Spec（2h 版）

> 状态：草案 v0.1（2026-12-10）。前端主视图待定，其余已对齐。
> 一句话：每天告诉 Agentic AI 开发者，哪些框架 / 概念在「真的被用起来」，哪些只是「被讨论」。
> 流程、数据源、创新点的汇总（演示和 PPT 用）：`docs/HOW_IT_WORKS.md`。

## 1. 已定决策
| 项 | 决定 |
| --- | --- |
| 赛道 | Agentic AI |
| 开发时间 | 约 2 小时 |
| 技术栈 | Python 管线 → 每日 JSON 快照 → 静态前端（GitHub Pages），无服务器 |
| 话题定义 | 固定实体清单 + 别名，关键词匹配（不做自动聚类） |
| 主视图 | **待定**（见 §7）。数据契约先定，前端晚点选 |

## 2. 实体清单（v0，12 个）
写在 `src/entities.yaml`，每个实体：`id`、`name`、`aliases`（用于 arXiv / HN / GitHub 查询）、`pypi`（可空）。

| id | 名称 | 别名（查询词） | PyPI 包（周下载，2026-12-10 实测） |
| --- | --- | --- | --- |
| mcp | Model Context Protocol | "model context protocol", MCP | `mcp` 9800 万 |
| a2a | Agent2Agent | "agent2agent", "A2A protocol" | `a2a-sdk` 339 万 |
| langgraph | LangGraph | langgraph | `langgraph` 1520 万 |
| crewai | CrewAI | crewai | `crewai` 58 万 |
| openai-agents | OpenAI Agents SDK | "openai agents sdk" | `openai-agents` 440 万 |
| claude-agent | Claude Code / Agent SDK | "claude code", "claude agent sdk" | `claude-agent-sdk` 1029 万 |
| google-adk | Google ADK | "agent development kit", "google adk" | `google-adk` 292 万 |
| smolagents | smolagents | smolagents | `smolagents` 17 万 |
| autogen | AutoGen | autogen | `autogen-agentchat` 13 万 |
| pydantic-ai | Pydantic AI | "pydantic ai", pydantic-ai | `pydantic-ai` 158 万 |
| browser-agent | Browser / computer-use agents | "browser use", "computer use", "GUI agent" | `browser-use` 189 万 |
| agent-memory | Agent memory | "agent memory", "long-term memory agent" | — |

## 3. 数据源（2h 只接 4 个，全部官方 API，已实测）
| 源 | 轴 | 每实体怎么取 | 时间窗 | 注意 |
| --- | --- | --- | --- | --- |
| arXiv API | Substance | `all:"<alias>"` + `submittedDate:[from TO to]`，取 `totalResults` 和前 3 条 | 昨天 vs 前天（UTC 自然日） | 一次批量拉两天的论文，在本地匹配；逐个查会 429 |
| GitHub Search | Substance | `"<alias>" created:<from>..<to>` 的 `total_count` + 按 stars 排序的前 3 个 | 同上 | 需要 `GITHUB_TOKEN`；**不支持 `OR`，每个别名单独查** |
| PyPI Stats | Substance | `/api/packages/<pkg>/overall?mirrors=false` 的按天下载序列（有 180 天） | 同上 | 无 PyPI 包的实体记为 null |
| Hacker News Algolia | Hype | `search?query=<alias>&tags=story&numericFilters=created_at_i>..` 的 `nbHits` + 前 3 条 | 同上 | **不支持 `OR`，每个别名单独查** |

时间窗：看昨天（UTC），和过去 7 天比（2026-12-10 定）。四个源都能按日期回算，不依赖历史快照。
Fast Bonus（有时间再接，复用同一套实体）：官方 Blog / `releases.atom` 的 RSS、npm、OSV（按最新版本查）。

## 4. 指标
算法 0.3（2026-12-10 定，基于 research/insight.md 简化，实现在 `src/scoring.py`）：每个实体和自己过去 7 天比的 Z-Score，加跨源协同熵。公式、字段和前端用法见 `docs/DATA_CONTRACT.md` v2。

## 5. 数据契约
见 `docs/DATA_CONTRACT.md`（v2），真实样例见 `docs/examples/latest.example.json`。

## 6. 每日更新
- GitHub Actions：`schedule`（每天一次）+ `workflow_dispatch`（手动一键刷新）。跑 `python -m src.pipeline`，把 `data/` 提交回仓库，然后 Pages 自动更新。
- 演示用已提交的快照，现场不依赖实时 API。

## 7. 前端
本节的 v1 版本已过时。前端设计见 [`DESIGN.md`](../DESIGN.md)，字段和显示规则见 [`DATA_CONTRACT.md`](DATA_CONTRACT.md)。

## 8. IBM Bob 的使用（评分项，边做边记）
- `docs/BOB_LOG.md`：每次用 Bob 记一行，写时间、模式（Plan / Code / Ask / Orchestrator）、做了什么、大约省了多少时间
- 计划用法：Plan 模式出本 spec 的实现计划；四个采集器交给 Bob 并行写；Bob 写指标的单元测试；可选：Bob Shell 在 Actions 里根据 `latest.json` 生成每日三句话简报

## 9. 2 小时时间表
| 时间 | 做什么 | 完成标准 |
| --- | --- | --- |
| 0:00–0:10 | 定稿 `entities.yaml`，建仓库结构 | 清单 commit |
| 0:10–0:50 | 四个采集器（Bob 并行写） | 每个都能单独跑，输出 `cur/prev/evidence` |
| 0:50–1:10 | `scoring.py` + `pipeline.py` | 生成 `data/latest.json` |
| 1:10–1:45 | 前端主视图 + 证据面板 + 数据源和更新时间标注 | 本地能打开、能点击 |
| 1:45–2:00 | Actions + Pages、整理 Bob 日志、录兜底视频 | 线上地址可访问 |

## 10. 不做
自动聚类、Granite / watsonx（除非 1:45 前还有余量）、账号体系、GDELT、Reddit / X / LinkedIn、任何 HTML 抓取。
