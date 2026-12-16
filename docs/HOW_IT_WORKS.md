# BobPulse — How it works

> 演示和 PPT 的取材来源。数字以 2026-12-10 的实测为准。字段细节见 `DATA_CONTRACT.md`，讲稿见 `hackathon/PITCH.md`。

## 1. 一句话
BobPulse 每天告诉 Agentic AI 开发者：在你的领域里，谁在真正升温，证据是什么。

## 2. 流程（5 步）

```
① 实体清单 ──► ② 拉 4 个源 ──► ③ 打分 ──► ④ Bob 核验 ──► ⑤ 页面展示
 (配置)          (8 天序列)       (公式)       (读证据网页)     (只读 JSON)
```

| 步骤 | 做什么 | 代码 | 耗时 |
| --- | --- | --- | --- |
| ① 实体清单 | 14 个实体（别名 + PyPI 包），4 个板块（Protocols / Frameworks & SDKs / Capabilities / My field: Agent Memory）。换一个领域就是换这份清单 | `src/make_latest.py` 顶部 | — |
| ② 拉数据 | 最近一个完整的 UTC 日加前 7 天，每个实体每个源得到 8 个数字，另存昨天最多 3 条证据。源失败标记 `ok:false`，绝不当成 0 | `src/make_latest.py` | 实测 434 秒（主要花在 GitHub） |
| ③ 打分 | 每个源算 `z = (昨天 − 7 天均值) / max(标准差, 1)`；数据太少的源不参与投票；实质 = 论文 / 代码 / 下载的 z 平均，热度 = HN 的 z；多源同时上涨则动量更高 | `src/scoring.py`（algo 0.3） | 不到 1 秒；改算法不用重新拉数据 |
| ④ Bob 核验 | `bob run` 挑出非平稳的实体（3–5 个），打开它们的证据网页，判断每条是否相关并写理由，给出 `confirmed` / `noise`，写每日简报。**不改任何分数** | `prompts/bob_insights.md`、`src/merge_bob.py` | 实测 76 秒 |
| ⑤ 页面 | 只读 `data/latest.json`，不做任何计算。按板块分组的表格，加上证据面板 | `web/` | — |

演示：①–③ 提前跑好；台上现场跑 ④，再刷新 ⑤。

## 3. 数据源

### 3.1 雷达层：参与打分，每次运行都会调用
| 源 | 接口 | 每天数什么 | 轴 |
| --- | --- | --- | --- |
| arXiv | `export.arxiv.org/api/query`，一次批量拉 8 天，在本地匹配 | 标题或摘要命中别名的论文数 | 实质 |
| GitHub | `api.github.com/search/repositories`，每个别名每天查一次 | 当天新建的相关仓库数 | 实质 |
| PyPI | `pypistats.org/api/packages/<pkg>/overall` | 当天下载量 | 实质 |
| Hacker News | `hn.algolia.com/api/v1/search`，只搜标题，关掉前缀和拼写容错 | 当天命中的帖子数 | 热度 |
| Bob 核验 | `bob run` 只打开证据链接（github.com、pypi.org、arxiv.org/abs、news.ycombinator.com），遵守 robots.txt | 不计数，只判断真伪 | — |

### 3.2 实测层：已验证可以接入（队友报告 `research/Agentic_AI_API_Report_ZH_EN.md`）
共 63 次请求，56 次成功，**3,495 条记录，61.7% 带正文**。

| 类别 | 已验证的接口 |
| --- | --- |
| 厂商博客 RSS（13 个） | OpenAI、Google AI、DeepMind、Google Developers、Mistral、HF Blog、LangChain、Microsoft Research、AWS ML、NVIDIA、IBM Research、IBM Newsroom、Qwen |
| 官方发版 Atom（6 个） | claude-code、anthropic-sdk-python、MCP python-sdk、A2A、Qwen-Agent、UI-TARS |
| 模型（11 个机构） | HF `api/models?author=`：ibm-granite、mistralai、meta-llama、google、microsoft、Qwen、deepseek-ai、zai-org、moonshotai、MiniMaxAI、ByteDance-Seed |
| 论文 | HF Daily Papers、OpenAlex、arXiv |
| 下载量 | PyPI、npm |
| 生态 | MCP Registry |
| 社区 | HN、Stack Overflow tag feed |
| 安全 | OSV、NVD |

接入方式：新源只要能给出"每个实体每天一个数"，就在 `sources[]` 里加一项、给一个权重，前端不用改。

### 3.3 排除的源和原因（合规是实测出来的）
| 源 | 原因 |
| --- | --- |
| The Decoder | 接口返回 200，但 robots.txt 对所有爬虫写了 `Disallow: */feed/`，不算"允许抓取" |
| EPO 专利 | 403，必须注册 |
| GDELT | 429 限流 |
| Heise / t3n 旧 feed 地址 | 404（可用地址：`heise.de/rss/heise-atom.xml`、`t3n.de/tag/kuenstliche-intelligenz/rss.xml`） |
| Reddit / X / LinkedIn | API 关闭、收费，或 ToS 禁止 |

## 4. 三个创新点
1. **和自己比**：每个实体和自己过去 7 天比，小框架突然加速也看得见，不会被体量大的压住。
2. **实质和热度分开算，再看多源共振**：论文、代码、下载说明有人在做，讨论说明有人在说；几个独立的源同时上涨才给高分。
3. **统计发现信号，Bob 核验信号**：分数由公式算，可以复现；Bob 打开证据网页，认出撞词、内容农场和空仓库，每条都写理由，人可以审核。

## 5. 真实例子（2026-12-09 对比前 7 天）
| 实体 | 状态 | 数据 | Bob |
| --- | --- | --- | --- |
| Browser / computer-use agents | 实质升温 | GitHub 新仓库 60 个，7 天均值约 39，+52% | confirmed，5 条证据都相关 |
| CrewAI | 实质升温 | GitHub 新仓库 44 个，比平时 +36%，z = 2.0 | confirmed，划掉 1 个空仓库和 1 个只有标题的占位仓库 |
| MCP | 讨论升温 | HN 当天 15 条，比平时 +40%；论文反而下降（z = −1.7） | confirmed，划掉疑似自动生成的克隆仓库（不同运行划掉 1–2 个） |
