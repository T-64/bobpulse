# 数据源清单 (Data Sources — 2h Sprint Edition)

> 最后更新：2026-12-10（实测补充国内外头部 AI 厂商官方 Blog / GitHub Release Atom / HF 机构流、OSV.dev，并按 **2 小时极速赛制** 重新分级）
> 合规红线：**100% 仅使用官方公开 API 或明确公开的 RSS/Atom Feed**（严格遵守 `robots.txt`、平台 ToS 及德国著作权法 § 44b UrhG，仅读取元数据，不爬取任何未授权 HTML 正文）。

---

## 🤝 团队分工状态（2026-12-10 实时同步）

> 本节供两位成员 + 各自 AI 实时对齐进度，避免重复开发或接口冲突。

### 成员 A（Alayne）— 已完成 ✅

| 文件 | 状态 | 说明 |
| --- | --- | --- |
| `src/pipeline/fetch_arxiv.py` | ✅ 已完成并实测 | arXiv API，支持 7 天窗口 + CN/US/EU 地区分层，≤1 req/3s，单线程串行 |
| `src/pipeline/fetch_github.py` | ✅ 已完成 | GitHub Search API，话题总量 + 7 天新增仓库 + 27 个机构组织活跃度（CN/US/EU 三区） |
| `src/pipeline/fetch_pypi.py` | ✅ 已完成并实测 | PyPI Stats，10 个包 day/week/month 下载量，实测 mcp=97,968,607/wk |
| `src/pipeline/fetch_qbitai.py` | ✅ 已完成并实测 | 量子位 WordPress REST API，7d 内 67 篇总计 / 33 篇相关，需浏览器 UA |
| `src/pipeline/score.py` | ✅ 已完成 | Z-Score + Shannon 熵 + Sigmoid，输出 momentum/substance_z/hype_z/convergence_index |
| `src/pipeline/run.py` | ✅ 已完成并实测 | 主入口，串联**四源** → `data/latest.json` + `data/history/daily-*.json`，支持 `--dry-run` / `--no-github` |
| `data/latest.json` | ✅ 真实数据已生成 | 2026-12-10：arXiv=142篇/7d，PyPI mcp=97,968,607/wk，QbitAI=33篇相关，momentum=37.0 |
| `requirements.txt` | ✅ | requests / python-dotenv / duckdb |

**成员 A 负责的采集器**（`DATA_SOURCES.md` 中的分类）：
- ✅ **第 5 项 arXiv API**（`academic_hf` 采集器的 arXiv 部分）
- ✅ **第 8 项 GitHub Search API**（`code_adoption` 采集器的 GitHub 部分）
- ✅ **第 9 项 PyPI Stats**（`code_adoption` 采集器的 PyPI 部分）
- ✅ **第 20 项 量子位 wp-json**（`buzz_security` 采集器，2026-12-10 实测通）
- ⏳ **第 6 项 HF Daily Papers + Hub API** — 尚未实现，待接手或由成员 B 合并

**待成员 A 下一步做的**：
- [ ] 在 `.env` 中加入 `GITHUB_TOKEN`，完整跑一次含机构活跃度的 GitHub 采集
- [ ] 实现 `fetch_hf.py`（HF Daily Papers + 机构模型流）或等待成员 B 合并

---

### 成员 B — 待认领 / 进行中 🔄

> 请成员 B 在此更新自己负责的模块状态。

| 采集器 | 对应数据源 | 状态 |
| --- | --- | --- |
| `rss_atom_collector.py` | 第 1–3、12、14 项（厂商 Blog RSS + GitHub releases.atom + Stack Overflow + 德语媒体） | ⬜ 待开始 |
| `academic_hf_collector.py` 的 HF 部分 | 第 4、6 项（HF 机构模型流 + Daily Papers） | ⬜ 待开始 |
| `code_adoption_collector.py` 的 MCP/npm 部分 | 第 10、11 项（MCP Registry + npm Stats） | ⬜ 待开始 |
| `buzz_security_collector.py` | 第 13、15、17 项（HN Algolia + GDELT + OSV.dev） | ⬜ 待开始 |

---

### 接口约定（成员 A → 成员 B）

所有采集器函数统一签名：

```python
def fetch(...) -> dict:
    return {
        "source": "<name>",          # 字符串标识
        "fetched_at": "<ISO 8601>",  # datetime.now(timezone.utc).isoformat()
        "window_days": N,            # 可选，适用时填写
        # ... 源特定字段
    }
```

输出汇总入口：`src/pipeline/run.py` → `data/latest.json`
历史归档：`data/history/daily-YYYY-MM-DD.json`
幂等锁：同一天已存在 `daily-*.json` 时 `run.py` 直接返回缓存，不重复调用 API。

---

---

## ⚡ 2 小时冲刺（2h Sprint）采集器收敛策略

由于总开发时间仅 **2 小时**，绝不能为每个网站单独写爬虫。以下 **6 大类别、19 项权威信源** 在工程上高度收敛为 **4 个免审批极速采集器**（用 IBM Bob 并行 Subagents 可在 15 分钟内全部写完跑通）：

1. **`rss_atom_collector.py`（1 个通用 XML 异步拉取器 = 通吃一手厂商博客 + GitHub 发版 + 德语媒体）**：只需维护一份 URL 列表，零额外代码同时覆盖 IBM / OpenAI / Google / Mistral / Qwen 官方博客、Anthropic / MCP 的 GitHub `releases.atom`，以及德国本土媒体（The Decoder / Heise / t3n）。
2. **`academic_hf_collector.py`（学术与模型权重）**：`arXiv API` + `Hugging Face API`（同时拉 `daily_papers` 与国内外头部 AI 机构最新模型动态）。
3. **`code_adoption_collector.py`（开源与真实安装量）**：`GitHub Search API` + `PyPI Stats` + `MCP Registry`（均免 Key 或单 `GITHUB_TOKEN` 直连 JSON）。
4. **`buzz_security_collector.py`（社区舆论与安全扫描）**：`Hacker News Algolia API`（免 Key）+ 可选 `GDELT 2.0` / `OSV.dev`（免 Key 批量查包漏洞）。

> **优先级图例（按 2h 赛制校准）**：
> - 🔴 **Must Have（前 40 分钟必通核心源）**：支撑「炒作 vs. 实质」象限与跨源证据链的最小闭环，全部免审批/已实测 `HTTP 200`。
> - 🟡 **Fast Bonus（10 分钟快接加分项）**：复用已有采集器或仅需 1 个免 Key 请求，视剩余时间一键开启。
> - 🟢 **Out of Scope / Pitch Only（2h 内绝不写代码）**：留作架构扩展性与终极 Pitch 路线图展示。

---

## 一、国内外头部 AI 厂商一手官方发布源（First-Party Frontier Releases）

> **核心价值**：2026 年 Agentic AI 的重磅突破（如 MCP、A2A、Claude Code、OpenAI Agents SDK、IBM Bob / Granite、Qwen / DeepSeek 新模型）往往**不先发 arXiv 论文，而是直接发官方博客、GitHub Release 或 Hugging Face 权重**。引入该层可防止把无 arXiv 论文的工业界核心突破误判为“纯媒体炒作”，并帮助德国 IBM / TWT 工程师跨时区第一时间捕捉中美欧前沿发布。

### 1. 主办方与海外头部 AI 厂商官方技术博客（RSS / Atom，全部实测 200 ✅）
- **信号类型**：一手官方技术发布、协议标准更新、企业级架构实践（计入 **Substance 技术实质分**）
- **已验证官方 Feed 清单**：
  | 厂商 / 机构 | 官方 RSS / Atom 地址 | 备注与工程踩坑提示 |
  |------------|---------------------|-------------------|
  | **IBM Research** | `https://research.ibm.com/rss` | 主场必加！⚠️ 该站缺 SSL 中间证书，Python 裸 `urllib` 会报错，须用 `httpx`/`requests` + `certifi` |
  | **IBM Newsroom** | `https://newsroom.ibm.com/announcements?pagetemplate=rss` | IBM 官方产品与战略级发布（watsonx / Bob / Quantum） |
  | **OpenAI** | `https://openai.com/news/rss.xml` | Agents SDK、新模型与工具调用官方公告 |
  | **Google AI Blog** | `https://blog.google/technology/ai/rss/` | Gemini 生态与 AI 产品动态 |
  | **Google DeepMind** | `https://deepmind.google/blog/rss.xml` | 前沿推理与具身/多智能体研究 |
  | **Google Developers** | `https://developers.googleblog.com/feeds/posts/default` | **A2A (Agent2Agent) 协议**、ADK 等开发者工具一手阵地 |
  | **Mistral AI** | `https://mistral.ai/rss.xml` | 欧洲旗舰 AI 厂商，契合德国/欧盟企业评委视角 |
  | **Hugging Face Blog** | `https://huggingface.co/blog/feed.xml` | `smolagents`、开源生态深度技术长文 |
  | **LangChain Blog** | `https://blog.langchain.com/rss.xml` | ⚠️ 必须用 `/rss.xml`（访问 `/rss/` 返回的是 HTML） |
  | **Microsoft / AWS / NVIDIA** | `https://www.microsoft.com/en-us/research/feed/`<br>`https://aws.amazon.com/blogs/machine-learning/feed/`<br>`https://developer.nvidia.com/blog/feed/` | 云巨头企业级 Agent 编排与推理加速博客（按关键词过滤） |
- **实现成本**：极低（全部塞入 `rss_atom_collector.py` 并发拉取，仅存标题 + 时间 + 摘要 + 原链接）
- **优先级**：🔴 Must Have

### 2. 国内头部 AI 厂商官方技术博客（RSS，实测 200 ✅）
- **信号类型**：中国头部开源大模型与 Agent 框架一手英文技术发布
- **已验证官方 Feed**：
  - **Alibaba Qwen（通义千问）Official Blog**：`https://qwenlm.github.io/blog/index.xml`
- **合规说明**：国内多数厂商官网与科技媒体无公开合规 RSS（见第六节排除说明），Qwen 官方英文博客提供标准 Hugo RSS 2.0，可直接安全接入。
- **优先级**：🔴 Must Have（与上表共用同一 RSS 采集器）

### 3. 无博客 RSS 巨头的一手发版流（GitHub 原生 `releases.atom`，实测 200 ✅）
- **信号类型**：核心 Agent 工具链与协议的官方版本迭代（解决 **Anthropic、MCP、A2A、国内大厂开源仓** 官网无博客 RSS 的盲区）
- **机制优势**：GitHub 任意公开仓库路径后追加 `/releases.atom` 即为官方公开 Atom Feed，**无需 API Key，且完全不消耗 GitHub REST/Search API 配额**。
- **重点订阅列表**：
  - **Anthropic & MCP / A2A 标准**：
    - `https://github.com/anthropics/claude-code/releases.atom`
    - `https://github.com/anthropics/anthropic-sdk-python/releases.atom`
    - `https://github.com/modelcontextprotocol/python-sdk/releases.atom`
    - `https://github.com/a2aproject/A2A/releases.atom`
  - **国内头部厂商核心 Agent 开源仓**：
    - `https://github.com/QwenLM/Qwen-Agent/releases.atom`
    - `https://github.com/bytedance/UI-TARS-desktop/releases.atom`
- **优先级**：🔴 Must Have（同样直接并入 `rss_atom_collector.py`）

### 4. 国内外头部机构模型发布监控（Hugging Face Org API，实测 200 ✅）
- **信号类型**：国内外顶流 AI 实验室一手开源权重上线与更新（完美替代去爬 DeepSeek / 智谱 / Kimi / MiniMax 官网）
- **接口**：`https://huggingface.co/api/models?author=<org>&sort=lastModified&limit=10`
- **已实测连通的重点监控机构（2026-12 校验）**：
  - **主办方与欧美核心**：`ibm-granite`、`mistralai`、`meta-llama`、`google`、`microsoft`
  - **中国头部六强**：`Qwen`（阿里）、`deepseek-ai`（DeepSeek）、`zai-org`（智谱 GLM —— ⚠️ *实测旧号 `THUDM` 已无近期更新，现主力模型均发在 `zai-org`*）、`moonshotai`（月之暗面 Kimi）、`MiniMaxAI`（MiniMax）、`ByteDance-Seed`（字节 Seed）
- **限流与合规**：官方开放 API，免 Key 可读（带 `HF_TOKEN` 更稳）
- **优先级**：🔴 Must Have（与第 6 项 Hugging Face 采集器合并请求）

---

## 二、学术前沿与论文—代码桥梁（Academic & Research-to-Code）

### 5. arXiv Official API
- **信号类型**：学术预印本数量、前沿算法研究热度
- **接口**：`https://export.arxiv.org/api/query`
- **查询示例**：`search_query=(cat:cs.AI+OR+cat:cs.MA+OR+cat:cs.SE)+AND+(all:agentic+OR+all:"LLM+agent"+OR+all:"model+context+protocol")&sortBy=submittedDate&sortOrder=descending&max_results=50`
- **限流与避坑**：`robots.txt` 禁止爬网页，但官方 API 明确免费开放（页面需保留 arXiv 致谢）。⚠️ 严禁并发，单线程请求间隔 ≥ 3–5 秒，遇 `429` 降级读取本地缓存快照。
- **优先级**：🔴 Must Have

### 6. Hugging Face Daily Papers & Hub API
- **信号类型**：高赞论文筛选、「论文 → GitHub 仓库 → 模型权重」确定性映射桥梁
- **接口**：
  - 每日精选论文：`https://huggingface.co/api/daily_papers`
  - Agent 模型检索：`https://huggingface.co/api/models?search=agent&sort=downloads&limit=30`
- **工程避坑**：`daily_papers` 原始 JSON 原生包含嵌套的 `paper.githubRepo`、`githubStars` 与 `ai_summary` 字段，直接解析原始 JSON（绕过 `huggingface_hub` SDK 丢字段问题），并按 Agentic 关键词过滤。
- **优先级**：🔴 Must Have

### 7. OpenAlex API
- **信号类型**：arXiv 论文背后的科研机构归属（如识别 IBM Research、ETH Zurich、MIT、Stanford 合作产出）
- **接口**：`https://api.openalex.org/works?filter=arxiv_id:{id}`
- **限流与合规**：开放学术图谱，免费额度充裕（10,000 次/日）
- **优先级**：🟢 Out of Scope（2h 冲刺内不做，可在 Pitch 中作为“机构研发溯源”扩展点展示）

---

## 三、开源工程落地与真实生态采用量（Engineering & Ecosystem Adoption）

### 8. GitHub REST / Search API
- **信号类型**：开源代码落地速度、Star 增量、活跃仓库规模
- **接口**：`https://api.github.com/search/repositories`
- **查询示例**：`q=topic:ai-agents+OR+topic:mcp+pushed:>2026-11-25&sort=stars&order=desc&per_page=50`
- **限流与避坑**：未认证搜索仅 10 次/分钟，**务必配置 `GITHUB_TOKEN`（升至 30 次/分钟，REST 5,000 次/小时）**，并开启 `ETag` / 本地缓存兜底。
- **优先级**：🔴 Must Have

### 9. PyPI Stats API
- **信号类型**：Python 生态 Agent 框架**真实工程采用量**（剥离 GitHub 刷星水分）
- **接口**：`https://pypistats.org/api/packages/<pkg>/recent`
- **核心追踪包（2026-12 实测周下载量）**：
  | 包名 | 周下载量级 | 代表生态 |
  |------|-----------|---------|
  | `mcp` | ~9,800 万 | Model Context Protocol 官方核心 |
  | `langgraph` | ~1,520 万 | 有状态图编排主流框架 |
  | `openai-agents` | ~440 万 | OpenAI 官方轻量 Agent SDK |
  | `crewai` | ~58 万 | 多智能体角色协作框架 |
  | `smolagents` | ~17 万 | Hugging Face 代码优先轻量 Agent |
  | `autogen-agentchat` | ~13 万 | 微软多智能体对话框架 |
- **限流与合规**：官方公开 API，免 Key，按日更新
- **优先级**：🔴 Must Have（6 个 GET 请求 1 秒拉完，图表对比冲击力极强）

### 10. MCP Registry（官方服务注册中心）
- **信号类型**：MCP Server 工具生态规模与每日新增插件扩张速度
- **接口**：`https://registry.modelcontextprotocol.io/v0/servers`
- **限流与合规**：官方公开 API，免 Key
- **优先级**：🔴 Must Have

### 11. npm Stats API
- **信号类型**：JavaScript / TypeScript 全栈工程师对 Agent 框架的采用速度
- **接口**：`https://api.npmjs.org/downloads/point/last-week/<pkg>`
- **重点追踪包**：`@modelcontextprotocol/sdk`、`ai`（Vercel AI SDK）、`@langchain/core`、`@openai/agents`
- **用途**：与 PyPI Stats 构成「Python vs. JS/TS 双轨渗透率对比」
- **优先级**：🟡 Fast Bonus（免 Key，URL 拼接即用，5 分钟可接完）

### 12. Stack Overflow – Tag RSS
- **信号类型**：工程师真实踩坑频率（工程落地摩擦度指标）
- **RSS 地址**：`https://stackoverflow.com/feeds/tag/langchain`、`/tag/mcp`、`/tag/llm-agent`
- **合规**：Stack Overflow 官方原生提供
- **优先级**：🟡 Fast Bonus（直接扔进 `rss_atom_collector.py` 即可）

---

## 四、开发者舆论、全球及德语区产业媒体（Community & Media Buzz — Hype 维度）

> **合规依据**：RSS 源严格遵循德国著作权法 **§ 44b UrhG** 文本与数据挖掘例外及 **GDPR 最小化原则**——仅读取出版方主动推送的 RSS 元数据（标题、发布时间、简短摘要、原链接），不抓正文网页、不存个人隐私（PII）。

### 13. Hacker News（Algolia Search API）
- **信号类型**：一线工程师社区讨论热度、真实褒贬情绪（Hype 与口碑风向标）
- **接口**：`https://hn.algolia.com/api/v1/search_by_date?query="agentic AI" OR "MCP" OR "coding agent"&tags=story&hitsPerPage=50`
- **限流与避坑**：免 Key，10,000 次/小时；避免单搜泛词 `"agent"`（噪音极大），使用组合精确词。
- **优先级**：🔴 Must Have

### 14. 德语区权威科技媒体 RSS（直击德国 IBM / TWT 评委主场共鸣）
- **信号类型**：DACH（德奥瑞）企业决策层与本土产业界 AI 关注热点
- **Feed 清单**：
  - **The Decoder**（德国第一梯队 AI 垂直媒体）：`https://the-decoder.de/feed/`（或英文版 `https://the-decoder.com/feed/`）
  - **Heise Online – KI 频道**（德国最具影响力的企业 IT 媒体）：`https://www.heise.de/thema/KI.rss` *(严格只读 RSS 元数据，绝不请求正文页)*
  - **t3n – KI 频道**（德国数字化转型与创新媒体，与 TWT 客户群高度重叠）：`https://t3n.de/tag/ki/feed/`
- **优先级**：🔴 Must Have（直接并入 `rss_atom_collector.py`，零额外开发成本，现场演示本土化加分极高）

### 15. GDELT 2.0 DOC API
- **信号类型**：全球 65+ 语种主流媒体新闻报道量与媒体情绪色调（Tone）
- **接口**：`https://api.gdeltproject.org/api/v2/doc/doc?query="agentic AI"&mode=artlist&maxrecords=100&format=json`
- **限流与避坑**：100% 免费开源科研接口、免 Key、仅含标题/URL/域名/情绪（零版权风险）。⚠️ 共享设施偶有高峰抖动，必须设 **3–5 秒短超时 + 失败自动降级本地快照**，绝不阻塞主流程。
- **优先级**：🟡 Fast Bonus（2h 内若网络顺畅直接开启；若响应慢则用 RSS 媒体流作为 Hype 主源）

### 16. 自定义 RSS 动态接入（User-Extensible Feed）
- **功能描述**：前端提供输入框，允许评委/开发者现场粘贴任意合规 RSS/Atom URL（如自家团队技术博客），实时拉取并纳入趋势看板。
- **优先级**：🟡 Fast Bonus（前后端共约 20 行代码，演示“系统可扩展性”的高光小功能）

---

## 五、安全治理与专利护城河（Security, Governance & Patents）

### 17. OSV.dev 开源漏洞 API（Google 维护，首选安全源 ✅）
- **信号类型**：所追踪的 PyPI / npm Agent 框架是否存在已知高危安全漏洞（聚合 GitHub Security Advisories `GHSA` + `PySEC` + `CVE`）
- **接口**：`POST https://api.osv.dev/v1/querybatch`
- **请求示例**：直接传入第 9/11 项的包名列表（如 `{"queries": [{"package": {"name": "langchain-core", "ecosystem": "PyPI"}}, {"package": {"name": "mcp", "ecosystem": "PyPI"}}]}`）
- **核心优势（实测 200 ✅）**：相比 NIST NVD，**完全免费、免 API Key、无严苛限流、毫秒级批量返回、100% 精确匹配包名零误报**，契合 IBM Trustworthy AI 与欧洲安全合规关切。
- **优先级**：🟡 Fast Bonus（1 个 POST 请求即可为仪表盘加上「框架安全健康徽章」，性价比极高）

### 18. NIST NVD API 2.0
- **信号类型**：美国国家漏洞数据库通用 CVE 检索
- **接口**：`https://services.nvd.nist.gov/rest/json/cves/2.0`
- **局限**：无 Key 限流严（5 次/30 秒）且新漏洞缺 CPE 配置，在 2h 赛制中由 **OSV.dev** 优先替代，仅保留作备选安全赛道说明。
- **优先级**：🟢 Out of Scope（由 OSV.dev 替代）

### 19. EPO Open Patent Services (OPS) v3.2
- **信号类型**：欧洲专利局 Agentic AI / 自动驾驶相关专利布局（慢层商业化护城河信号）
- **接口**：`https://ops.epo.org/3.2/rest-services/published-data/search`（需 OAuth2，返回重型 XML）
- **优先级**：🟢 Out of Scope（2h 冲刺内绝不编写，仅在 Pitch 结尾作为“学术 → 开源 → 专利”长期演进愿景提及）

### 20. 量子位（QbitAI）WordPress REST API ✅ 实测可用
- **信号类型**：中国头部 AI 垂直媒体的热点报道（Hype 维度，补充中文社区舆论视角）
- **接口**：`https://www.qbitai.com/wp-json/wp/v2/posts?per_page=20&_fields=id,date,title,link,excerpt`
- **实测状态（2026-12-10 ✅）**：
  - `HTTP 200`，返回标准 WordPress REST JSON，包含 `id`、`date`、`title.rendered`、`link`、`excerpt.rendered` 字段
  - 今日实测最新文章：「激辩 Agent 时代——21 位 AI 一线大牛在北京分享的年度认知」（2026-12-10T18:39:10）
  - `robots.txt` 仅 `Disallow: /wp-admin/`，REST API 路径未禁止
- **关键词过滤**：从标题/摘要中筛选 `agent|智能体|大模型|agentic|MCP|LLM` 等关键词，过滤娱乐/资本类非技术文章
- **合规说明**：
  - WordPress REST API 为平台**主动开放**的机器可读接口（非爬取 HTML），符合赛题 *"only what is permitted"* 原则
  - 仅读取元数据（标题、时间、摘要、链接），不获取正文全文，满足 GDPR 数据最小化原则
  - `robots.txt` 未禁止 REST API 路径，ToS 无明文禁止只读公开内容 API 访问
- **限流与避坑**：无官方限流说明，建议 `per_page≤50`，请求间隔 ≥ 1 秒；若返回 `429` 则退避 10 秒后重试
- **所属采集器**：`buzz_security_collector.py`（与 HN Algolia 同采集器，均为 Hype 维度）
- **优先级**：🟡 Fast Bonus（单个 GET 请求即可，5 分钟接入，演示"中文视角 Hype 信号"差异化亮点）

---

## 六、明确排除的来源与合规替代方案（Compliance Guardrails）

| 排除来源 / 行为 | 排除原因（2026-12 现行状态） | 本方案的 100% 合规替代通道 |
|----------------|-----------------------------|---------------------------|
| **Reddit（API & 网页 & 旧 RSS）** | 2026 年 10 月底关闭新公开 API 申请，11 月停用 RSS，`.json` 返回 403，2027 年 3 月彻底关停剩余公开 API | **Hacker News Algolia API** + **Stack Overflow Tag RSS** |
| **Twitter / X** | 严格付费墙，免费层无法做趋势检索 | **Hacker News** + **一手厂商官方 RSS** |
| **LinkedIn** | ToS 明确禁止任何自动化抓取 | 不采集任何职场社交与个人档案数据（严守 GDPR） |
| **无公开 RSS 的 AI 厂商官网 HTML 爬取**<br>*(如 Anthropic、DeepSeek、智谱、Kimi 官网页面)* | 官网多为 Next.js SPA 且未开放 RSS（实测 `/rss.xml` 均 `404`），强爬 HTML 违反赛题 *"only what is permitted"* 原则 | **GitHub 官方 `releases.atom`** + **Hugging Face 机构号 API (`?author=`)** |
| **机器之心 jiqizhixin.com**（所有路径） | 实测：`/rss` 302→`/data-service`，`/feed.xml` 404，wp-json 返回 HTML（非 WordPress，为自研 Next.js SPA），无任何公开机器可读接口 | **GDELT 全域媒体索引**（`site:jiqizhixin.com` 过滤）+ **国内六强 HF / GitHub 官方源** |
| **新智元 xinzhiyuan.com**（所有路径） | 实测：官网 DNS/连接超时，全部路径（`/feed`、`/rss.xml`、`wp-json`）均返回 `403` 或 `000` 超时，境外不可达 | **GDELT 全域媒体索引**（若收录）+ **Qwen / 中国机构 HF 官方源** |
| **量子位 qbitai.com `/feed` RSS** | 实测：`/feed`、`/rss.xml`、`/feed.xml` 全部返回 `HTTP 403`（服务器主动屏蔽非浏览器 RSS 读取器） | ✅ **已用 `wp-json` REST API 替代**（见第 20 项） |

---

## 七、数据源信号覆盖矩阵

| 类别与数据源 | 一手官方权威度 | 学术深度 | 工程落地 | 社区/媒体热度 | 德语/欧洲视角 | 所属采集器 | 2h 优先级 |
|-------------|:------------:|:-------:|:-------:|:------------:|:------------:|-----------|:--------:|
| 1–2. 国内外头部厂商官方 Blog RSS | ⭐⭐⭐ | ⭐⭐ | ⭐⭐ | ⭐ | ⭐（含 Mistral） | `rss_atom` | 🔴 |
| 3. 巨头核心仓 GitHub `releases.atom` | ⭐⭐⭐ | — | ⭐⭐⭐ | — | — | `rss_atom` | 🔴 |
| 4. 国内外顶流机构 HF 模型流 | ⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐ | ⭐ | — | `academic_hf` | 🔴 |
| 5. arXiv Official API | — | ⭐⭐⭐ | ⭐ | — | — | `academic_hf` | 🔴 |
| 6. Hugging Face Daily Papers | — | ⭐⭐⭐ | ⭐⭐ | ⭐⭐ | — | `academic_hf` | 🔴 |
| 8. GitHub Search API | — | ⭐ | ⭐⭐⭐ | ⭐⭐ | — | `code_adoption` | 🔴 |
| 9. PyPI Stats | — | — | ⭐⭐⭐ | — | — | `code_adoption` | 🔴 |
| 10. MCP Registry | ⭐⭐ | — | ⭐⭐⭐ | ⭐ | — | `code_adoption` | 🔴 |
| 13. Hacker News (Algolia) | — | ⭐ | ⭐⭐ | ⭐⭐⭐ | — | `buzz_security` | 🔴 |
| 14. 德语科技媒体 RSS (Decoder/Heise/t3n) | — | — | ⭐ | ⭐⭐⭐ | ⭐⭐⭐ | `rss_atom` | 🔴 |
| 11. npm Stats | — | — | ⭐⭐⭐ | — | — | `code_adoption` | 🟡 |
| 12. Stack Overflow Tag RSS | — | — | ⭐⭐ | ⭐⭐ | — | `rss_atom` | 🟡 |
| 15. GDELT 2.0 DOC API | — | — | — | ⭐⭐⭐ | ⭐⭐ | `buzz_security` | 🟡 |
| 16. 自定义 RSS 导入 | 用户定义 | — | — | ⭐ | ⭐ | `rss_atom` | 🟡 |
| 17. OSV.dev 开源漏洞批量查询 | ⭐⭐ | — | ⭐⭐⭐ | — | ⭐⭐（合规安全） | `buzz_security` | 🟡 |
| **20. 量子位 wp-json REST API** ✅ | — | — | — | ⭐⭐⭐（中文舆论） | — | `buzz_security` | 🟡 |
| 7 / 18 / 19. OpenAlex / NVD / EPO | ⭐⭐ | ⭐⭐ | ⭐ | — | ⭐⭐ | *不编码（Pitch 路线图）* | 🟢 |
| ~~机器之心~~（所有路径） | — | — | — | — | — | *排除（Next.js SPA，无公开 API）* | ❌ |
| ~~新智元~~（所有路径） | — | — | — | — | — | *排除（境外不可达，全路径 403）* | ❌ |
| ~~量子位 `/feed` RSS~~ | — | — | — | — | — | *排除（`/feed` 403，改用 wp-json）* | ❌ |

---

## 八、基于上述矩阵的 4 个核心跨源增值指标（2h 可直接算完）

1. **Hype vs. Substance（炒作 vs. 实质正交坐标）**
   - **Substance（硬核实质轴）**：一手厂商官方发布（Blog/Release/HF 机构上新） + arXiv 论文 + GitHub 代码增长 + PyPI/MCP 真实安装生态。
   - **Hype（舆论热度轴）**：Hacker News 讨论热度 + 德语/全球媒体报道密度（The Decoder / Heise / t3n / GDELT）。
   - **一眼分层**：右下角高实质低炒作 = **💎 Stealth Alpha（潜伏技术突破）**；左上角高舆论低代码/无一手发布 = **🫧 Media Hype（媒体泡沫）**。
2. **Momentum Score（综合动量分，0–100）**
   - 对子主题的多源活跃度做标准化加权 + 跨源共振奖励（同时在论文/官方发布、开源代码、社区出现的话题得分显著高于单一渠道自嗨）。
3. **Framework Adoption & Security Pulse（框架采用增速 + 安全健康度）**
   - 结合 PyPI（可选加 npm）真实下载量与 **OSV.dev** 实时漏洞数，告诉 IBM / TWT 工程师：“哪个 Agent 框架正在爆发，且当前无高危未修复漏洞，可以放心选型”。
4. **Paper / Release-to-Ecosystem Chain（跨源传导证据链）**
   - 点击任一热点（如 MCP、A2A、Granite 4、Qwen4/DeepSeek），直接展示从「一手官方 Blog / arXiv 论文」→「HF 模型 / GitHub 仓库」→「HN / 德国媒体讨论」的完整实证链接。
