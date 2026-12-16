# BobPulse AI Radar · Agentic AI 数据源实测报告 / API Evaluation Report

**IBM × TWT Bobathon · 2026-12-10 · 中文 / English**

[逐源结果 / Inventory](#inventory) · [数据样例 / Examples](#examples) · [异常与注册 / Access](#access) · [接入方案 / Integration](#integration)

## 1. 结论与统计口径 / Findings and scope

论文、代码、发版、包下载量、社区讨论和安全公告均可匿名获取。第二轮得到 **3,495 条候选记录**，其中 **2,158 条（61.7%）**含摘要、描述、发版说明或帖子正文。两小时演示可以直接使用这些来源。欧洲专利局 OPS 是唯一明确要求注册的受测服务。

Papers, repositories, releases, downloads, discussions and advisories were accessible anonymously. The second run collected **3,495 candidate records**. **2,158 (61.7%)** contained an abstract, description, release note or post text. These sources cover the two-hour demo. European Patent Office OPS was the only tested service that explicitly required registration.

| 指标 / Measure | 第一轮 / Probe | 第二轮 / Collection |
| --- | --- | --- |
| 请求记录 / Logged attempts | 66 | 63 |
| HTTP 200 | 55 | 56 |
| 含记录 / Non-empty | 54 | 56 |
| 空结果 / Empty success | 1 | 0 |
| HTTP 400 / 422 | 2 | 0 |
| HTTP 404 | 4 | 4 |
| HTTP 403 | 1 | 1 |
| HTTP 429 | 0 | 2 |
| 超时 / Timeout | 4 | 0 |

两轮查询、分页和重试次数不同。同一服务可能计入多次。第二轮另外补查 10 个包的注册表元数据，合并到下载记录。原清单第 16 项自定义 RSS 是输入功能，没有固定端点。

Queries, page sizes and retries varied. A service may appear several times. Ten additional package registry lookups enriched existing download records outside the second-run count. Item 16, custom RSS input, has no fixed endpoint.

样本含跨源重复项和通用 AI 内容。“有说明”统计预览程序识别的非空文本，包含短描述。模型卡正文、外链文章和完整历史分页均未采集。下表链接对应实际请求，字段随记录变化。

The sample includes duplicates and general AI content. “With text” counts non-empty fields recognized by the preview, including short descriptions. Model card bodies, linked articles and exhaustive pagination were outside this sample. Links below identify tested requests. Fields vary by record.

<a id="inventory"></a>

## 2. 按来源逐项核对 / Endpoint inventory

### 2.1 厂商博客 / Vendor feeds · §1–2

标题、日期、链接、分类和作者。先读 description 或 summary，再检查 content、encoded。HF Blog 本轮 933 条均缺说明。

Read titles, dates, links, categories and authors. Check description or summary, then content and encoded. All 933 HF Blog entries lacked descriptive text.

| 来源与请求 / Source and request | HTTP | 记录 / Rows | 有说明 / With text | 样例或周下载 / Sample or weekly downloads |
| --- | --- | --- | --- | --- |
| [Qwen RSS](https://qwenlm.github.io/blog/index.xml) | 200 | 44 | 44 | — |
| [aws.amazon.com/blogs/machine-learning/feed/](https://aws.amazon.com/blogs/machine-learning/feed/) | 200 | 20 | 20 | — |
| [blog.google/technology/ai/rss/](https://blog.google/technology/ai/rss/) | 200 | 20 | 20 | — |
| [blog.langchain.com/rss.xml](https://blog.langchain.com/rss.xml) | 200 | 100 | 98 | — |
| [deepmind.google/blog/rss.xml](https://deepmind.google/blog/rss.xml) | 200 | 100 | 64 | — |
| [developer.nvidia.com/blog/feed/](https://developer.nvidia.com/blog/feed/) | 200 | 100 | 100 | — |
| [developers.googleblog.com/feeds/posts/default](https://developers.googleblog.com/feeds/posts/default) | 200 | 20 | 20 | — |
| [huggingface.co/blog/feed.xml](https://huggingface.co/blog/feed.xml) | 200 | 933 | 0 | — |
| [mistral.ai/rss.xml](https://mistral.ai/rss.xml) | 200 | 99 | 36 | — |
| [newsroom.ibm.com/announcements?pagetemplate=rss](https://newsroom.ibm.com/announcements?pagetemplate=rss) | 200 | 5 | 4 | — |
| [openai.com/news/rss.xml](https://openai.com/news/rss.xml) | 200 | 1453 | 1345 | — |
| [research.ibm.com/rss](https://research.ibm.com/rss) | 200 | 20 | 19 | — |
| [www.microsoft.com/en-us/research/feed/](https://www.microsoft.com/en-us/research/feed/) | 200 | 10 | 10 | — |

### 2.2 官方发版 / Release feeds · §3

六个 Atom 源提供版本、时间、链接和发版说明。按仓库与版本去重，标记预发布版本。

Six Atom feeds supplied versions, timestamps, links and release notes. Deduplicate by repository and version. Flag prereleases.

| 来源与请求 / Source and request | HTTP | 记录 / Rows | 有说明 / With text | 样例或周下载 / Sample or weekly downloads |
| --- | --- | --- | --- | --- |
| [github.com/QwenLM/Qwen-Agent/releases.atom](https://github.com/QwenLM/Qwen-Agent/releases.atom) | 200 | 10 | 10 | v0.0.26 |
| [github.com/a2aproject/A2A/releases.atom](https://github.com/a2aproject/A2A/releases.atom) | 200 | 10 | 10 | v1.1.0-rc |
| [github.com/anthropics/anthropic-sdk-python/releases.atom](https://github.com/anthropics/anthropic-sdk-python/releases.atom) | 200 | 10 | 10 | v2.19.0 |
| [github.com/anthropics/claude-code/releases.atom](https://github.com/anthropics/claude-code/releases.atom) | 200 | 10 | 10 | v2.1.341 |
| [github.com/bytedance/UI-TARS-desktop/releases.atom](https://github.com/bytedance/UI-TARS-desktop/releases.atom) | 200 | 10 | 10 | v0.3.1 |
| [github.com/modelcontextprotocol/python-sdk/releases.atom](https://github.com/modelcontextprotocol/python-sdk/releases.atom) | 200 | 10 | 10 | v2.3.0 |

### 2.3 模型 / Models · §4, 6

11 个机构各取 10 条，另取 30 条搜索结果。保留 modelId、tags、pipeline_tag、downloads、likes、lastModified 和可用的 cardData。需另行核验 Agent 能力。

Ten records per organization plus 30 search results. Retain modelId, tags, pipeline_tag, downloads, likes, lastModified and available cardData. Verify agent capabilities separately.

| 来源与请求 / Source and request | HTTP | 记录 / Rows | 有说明 / With text | 样例或周下载 / Sample or weekly downloads |
| --- | --- | --- | --- | --- |
| [HF ByteDance-Seed](https://huggingface.co/api/models?author=ByteDance-Seed&sort=lastModified&limit=10&full=true&cardData=true) | 200 | 10 | 0 | ByteDance-Seed/GenFirst |
| [HF MiniMaxAI](https://huggingface.co/api/models?author=MiniMaxAI&sort=lastModified&limit=10&full=true&cardData=true) | 200 | 10 | 0 | MiniMaxAI/MiniMax-H3 |
| [HF Qwen](https://huggingface.co/api/models?author=Qwen&sort=lastModified&limit=10&full=true&cardData=true) | 200 | 10 | 0 | Qwen/Qwen4-35B-A3B-FP8 |
| [HF deepseek-ai](https://huggingface.co/api/models?author=deepseek-ai&sort=lastModified&limit=10&full=true&cardData=true) | 200 | 10 | 0 | deepseek-ai/DeepSeek-V4.1-Flash-1017 |
| [HF google](https://huggingface.co/api/models?author=google&sort=lastModified&limit=10&full=true&cardData=true) | 200 | 10 | 0 | google/gnm-v3 |
| [HF ibm-granite](https://huggingface.co/api/models?author=ibm-granite&sort=lastModified&limit=10&full=true&cardData=true) | 200 | 10 | 0 | ibm-granite/granite-speech-4.1-2b-nar |
| [HF meta-llama](https://huggingface.co/api/models?author=meta-llama&sort=lastModified&limit=10&full=true&cardData=true) | 200 | 10 | 0 | meta-llama/Prompt-Guard-86M |
| [HF microsoft](https://huggingface.co/api/models?author=microsoft&sort=lastModified&limit=10&full=true&cardData=true) | 200 | 10 | 0 | microsoft/Sico-GUI-9B |
| [HF mistralai](https://huggingface.co/api/models?author=mistralai&sort=lastModified&limit=10&full=true&cardData=true) | 200 | 10 | 0 | mistralai/Mistral-Multimodal-Embed-1B |
| [HF model search](https://huggingface.co/api/models?search=agent&sort=downloads&limit=30&full=true&cardData=true) | 200 | 30 | 0 | agentionai/Qwen3.8-Flash-Next-Gyro-GGUF |
| [HF moonshotai](https://huggingface.co/api/models?author=moonshotai&sort=lastModified&limit=10&full=true&cardData=true) | 200 | 10 | 0 | moonshotai/Kimi-K3 |
| [HF zai-org](https://huggingface.co/api/models?author=zai-org&sort=lastModified&limit=10&full=true&cardData=true) | 200 | 10 | 0 | zai-org/GLM-5.3-Flash-BF16 |

### 2.4 学术研究 / Research · §5–7

arXiv 提供摘要、作者、分类、时间和论文链接。HF Daily Papers 另有投票、评论及可选的 paper.githubRepo、ai_summary、githubStars。OpenAlex 提供机构、引用和 DOI，20 条摘要由词位索引还原。

arXiv supplies abstracts, authors, categories, dates and links. HF Daily Papers adds votes, comments and optional paper.githubRepo, ai_summary and githubStars. OpenAlex supplies affiliations, citations and DOIs. Twenty abstracts were reconstructed from token positions.

| 来源与请求 / Source and request | HTTP | 记录 / Rows | 有说明 / With text | 样例或周下载 / Sample or weekly downloads |
| --- | --- | --- | --- | --- |
| [HF papers](https://huggingface.co/api/daily_papers) | 200 | 50 | 50 | — |
| [OpenAlex search](https://api.openalex.org/works?search=agentic+AI&per-page=25) | 200 | 25 | 20 | — |
| [arXiv](https://export.arxiv.org/api/query?search_query=%28cat%3Acs.AI+OR+cat%3Acs.MA+OR+cat%3Acs.SE%29+AND+%28all%3Aagentic+OR+all%3A%22LLM+agent%22+OR+all%3A%22model+context+protocol%22%29&sortBy=submittedDate&sortOrder=descending&max_results=20) | 200 | 20 | 20 | — |

### 2.5 代码仓库 / Repositories · §8

按两个 topic 分别查询近期推送的仓库。保留 ID、简介、Star、Fork、语言、许可证、标签和时间。按仓库 ID 合并。

Two topic searches selected recently pushed repositories. Keep IDs, descriptions, stars, forks, languages, licenses, topics and timestamps. Merge by repository ID.

| 来源与请求 / Source and request | HTTP | 记录 / Rows | 有说明 / With text | 样例或周下载 / Sample or weekly downloads |
| --- | --- | --- | --- | --- |
| [GitHub ai-agents](https://api.github.com/search/repositories?q=topic%3Aai-agents+pushed%3A%3E2026-11-25&sort=stars&per_page=30) | 200 | 30 | 30 | — |
| [GitHub mcp](https://api.github.com/search/repositories?q=topic%3Amcp+pushed%3A%3E2026-11-25&sort=stars&per_page=30) | 200 | 30 | 30 | — |

### 2.6 包下载量 / Package downloads · §9, 11

PyPI 提供日、周、月下载量。npm 提供起止日期和下载量。另从包注册表补充简介、版本和可用的许可证、依赖、项目链接。

PyPI provides daily, weekly and monthly downloads. npm provides dates and counts. Registry metadata adds descriptions, versions and available licenses, dependencies and project links.

| 来源与请求 / Source and request | HTTP | 记录 / Rows | 有说明 / With text | 样例或周下载 / Sample or weekly downloads |
| --- | --- | --- | --- | --- |
| [PyPI autogen-agentchat](https://pypistats.org/api/packages/autogen-agentchat/recent) | 200 | 1 | 1 | 133,503 / 周 week · [元数据 / metadata](https://pypi.org/pypi/autogen-agentchat/json) |
| [PyPI crewai](https://pypistats.org/api/packages/crewai/recent) | 200 | 1 | 1 | 583,250 / 周 week · [元数据 / metadata](https://pypi.org/pypi/crewai/json) |
| [PyPI langgraph](https://pypistats.org/api/packages/langgraph/recent) | 200 | 1 | 1 | 15,242,653 / 周 week · [元数据 / metadata](https://pypi.org/pypi/langgraph/json) |
| [PyPI mcp](https://pypistats.org/api/packages/mcp/recent) | 200 | 1 | 1 | 97,968,607 / 周 week · [元数据 / metadata](https://pypi.org/pypi/mcp/json) |
| [PyPI openai-agents](https://pypistats.org/api/packages/openai-agents/recent) | 200 | 1 | 1 | 4,447,258 / 周 week · [元数据 / metadata](https://pypi.org/pypi/openai-agents/json) |
| [PyPI smolagents](https://pypistats.org/api/packages/smolagents/recent) | 200 | 1 | 1 | 174,765 / 周 week · [元数据 / metadata](https://pypi.org/pypi/smolagents/json) |
| [npm ai](https://api.npmjs.org/downloads/point/last-week/ai) | 200 | 1 | 1 | 49,957,210 / 周 week · [元数据 / metadata](https://registry.npmjs.org/ai/latest) |
| [npm @langchain/core](https://api.npmjs.org/downloads/point/last-week/@langchain/core) | 200 | 1 | 1 | 9,412,956 / 周 week · [元数据 / metadata](https://registry.npmjs.org/@langchain%2Fcore/latest) |
| [npm @modelcontextprotocol/sdk](https://api.npmjs.org/downloads/point/last-week/@modelcontextprotocol/sdk) | 200 | 1 | 1 | 100,419,668 / 周 week · [元数据 / metadata](https://registry.npmjs.org/@modelcontextprotocol%2Fsdk/latest) |
| [npm @openai/agents](https://api.npmjs.org/downloads/point/last-week/@openai/agents) | 200 | 1 | 1 | 2,233,797 / 周 week · [元数据 / metadata](https://registry.npmjs.org/@openai%2Fagents/latest) |

### 2.7 MCP 注册中心 / MCP Registry · §10

保留 server.name、version、description、repository、packages 和 _meta 等可用字段。两个版本可能重叠。

Keep available server.name, version, description, repository, packages and _meta. The two API versions may overlap.

| 来源与请求 / Source and request | HTTP | 记录 / Rows | 有说明 / With text | 样例或周下载 / Sample or weekly downloads |
| --- | --- | --- | --- | --- |
| [MCP v0.1](https://registry.modelcontextprotocol.io/v0.1/servers?limit=50) | 200 | 50 | 50 | — |
| [MCP v0](https://registry.modelcontextprotocol.io/v0/servers?limit=5&search=github) | 200 | 5 | 5 | — |

### 2.8 开发者社区 / Community · §12–13

HN 保留 objectID、标题、外链、积分、评论数、时间和可选 story_text。Stack Overflow Atom 提供问题摘要和标签。

HN supplies objectID, title, external URL, points, comment count, dates and optional story_text. Stack Overflow Atom supplies question summaries and tags.

| 来源与请求 / Source and request | HTTP | 记录 / Rows | 有说明 / With text | 样例或周下载 / Sample or weekly downloads |
| --- | --- | --- | --- | --- |
| [HN agentic AI](https://hn.algolia.com/api/v1/search_by_date?query=agentic+AI&tags=story&hitsPerPage=20) | 200 | 20 | 10 | — |
| [HN coding agent](https://hn.algolia.com/api/v1/search_by_date?query=coding+agent&tags=story&hitsPerPage=20) | 200 | 20 | 3 | — |
| [HN model context protocol](https://hn.algolia.com/api/v1/search_by_date?query=model+context+protocol&tags=story&hitsPerPage=20) | 200 | 20 | 10 | — |
| [SO llm-agent](https://stackoverflow.com/feeds/tag/llm-agent) | 404 | 0 | 0 | — |
| [SO mcp](https://stackoverflow.com/feeds/tag/mcp) | 404 | 0 | 0 | — |
| [stackoverflow.com/feeds/tag/langchain](https://stackoverflow.com/feeds/tag/langchain) | 200 | 30 | 30 | — |

### 2.9 产业媒体 / Media · §14–15

The Decoder 两个语言版本均提供标题、描述、时间和链接。跨语言转载需去重。GDELT 未获得记录。

Both Decoder editions supplied titles, descriptions, timestamps and links. Deduplicate translated coverage. GDELT returned no usable records.

| 来源与请求 / Source and request | HTTP | 记录 / Rows | 有说明 / With text | 样例或周下载 / Sample or weekly downloads |
| --- | --- | --- | --- | --- |
| [GDELT](https://api.gdeltproject.org/api/v2/doc/doc?query=%22agentic+AI%22&mode=artlist&maxrecords=10&format=json) | 429 | 0 | 0 | — |
| [GDELT retry](https://api.gdeltproject.org/api/v2/doc/doc?query=%22agentic%20AI%22&mode=artlist&maxrecords=30&format=json) | 429 | 0 | 0 | — |
| [t3n.de/tag/ki/feed/](https://t3n.de/tag/ki/feed/) | 404 | 0 | 0 | — |
| [the-decoder.com/feed/](https://the-decoder.com/feed/) | 200 | 10 | 10 | — |
| [the-decoder.de/feed/](https://the-decoder.de/feed/) | 200 | 10 | 10 | — |
| [www.heise.de/thema/KI.rss](https://www.heise.de/thema/KI.rss) | 404 | 0 | 0 | — |

### 2.10 安全公告 / Advisories · §17–18

OSV 用 POST 按包批量返回公告 ID 和修改时间，每条结果代表一个包。NVD 按 LangChain 关键词查询，保留 CVE 描述、参考链接、时间和可用评分。判断版本风险时还要核对受影响版本。

OSV POST returns advisory IDs and modification times, with one result per package. NVD keyword search retains CVE descriptions, references, dates and available scores. Check affected versions before drawing conclusions about an installed release.

| 来源与请求 / Source and request | HTTP | 记录 / Rows | 有说明 / With text | 样例或周下载 / Sample or weekly downloads |
| --- | --- | --- | --- | --- |
| [NVD](https://services.nvd.nist.gov/rest/json/cves/2.0?keywordSearch=LangChain&resultsPerPage=30) | 200 | 30 | 30 | — |
| [OSV](https://api.osv.dev/v1/querybatch) | 200 | 11 | 0 | — |

### 2.11 欧洲专利 / European patents · §19

匿名查询被拒，专利字段尚待验证。

Anonymous access was denied. Patent fields remain unverified.

| 来源与请求 / Source and request | HTTP | 记录 / Rows | 有说明 / With text | 样例或周下载 / Sample or weekly downloads |
| --- | --- | --- | --- | --- |
| [EPO](https://ops.epo.org/3.2/rest-services/published-data/search?q=ti%3D%22agentic+AI%22) | 403 | 0 | 0 | — |

<a id="examples"></a>

## 3. 数据样例 / Evidence examples

**论文与代码。** 第二轮 50 篇 HF 论文中，26 条含仓库链接。以下第一轮样例可用论文 ID 和仓库 URL 建立关联。

**Paper to code.** 26 of 50 HF papers in the second run included a repository link. The first-run excerpt below illustrates how to join a paper ID to a repository URL.

~~~json
{
  "title": "Hy-Embodied-Apexio-1.0: Always-On Perceptual Embodied X-agent for Interactive Operations",
  "id": "2612.13810",
  "publishedAt": "2026-12-08T00:00:00.000Z",
  "githubRepo": "https://github.com/Tencent-Hunyuan/Hy-Embodied-Apexio-1.0"
}
~~~

**摘要与来源。** arXiv 样例研究如何评价多智能体自主研究系统，涉及持续学习、创意多样性与协作加速。该句为报告概述，原始英文摘要位于 summary。感谢 arXiv 提供开放接口。

**Abstract provenance.** One arXiv paper evaluates autonomous research through continual learning, idea diversity and collaborative speedup. This paraphrases the paper. Its original abstract is stored in summary. We thank arXiv for open API access.

[On the science of autonomous research and discovery I](http://arxiv.org/abs/2612.15488v1)

**统计数据。** 下例来自第二轮 PyPI。下载量会受到自动化安装和重复安装影响。计算变化时应保存采集日期和统计窗口。

**Usage signals.** This second-run PyPI example includes automated and repeat installations. Store observation dates and window definitions when calculating changes.

~~~json
{
  "package": "mcp",
  "type": "recent_downloads",
  "data": {
    "last_day": 15423224,
    "last_month": 371865168,
    "last_week": 97968607
  },
  "metadata_url": "https://pypi.org/pypi/mcp/json"
}
~~~

**社区与安全。** HN 的 60 条记录中有 23 条含帖子正文。OSV 第一轮对 langchain-core 和 mcp 分别返回 18 和 17 条历史公告。NVD 首轮关键词匹配总数为 83，第二轮只取 30 条。

**Discussion and security.** 23 of 60 HN records included post text. The initial OSV query returned 18 historical advisories for langchain-core and 17 for mcp. NVD reported 83 keyword matches in the first run. The second run sampled 30.

<a id="access"></a>

## 4. 异常、修复与人工操作 / Failures, fixes and manual steps

| 来源 / Source | 观察结果 / Observation | 处理 / Action |
| --- | --- | --- |
| GitHub Search | 组合限定符返回 422 / Combined qualifiers returned 422 | 拆分 topic 后两次成功，按 ID 合并 / Separate topic queries succeeded. Merge by ID. |
| HN | 组合 OR 返回 200 但为空 / OR query returned zero hits | 三个词分开检索，每次返回 20 条 / Three individual searches returned 20 each. |
| OpenAlex | arxiv_id 过滤器返回 400 / Invalid filter | 关键词查询成功，精确关联仍需验证 / Keyword search works. Verify exact matches separately. |
| arXiv | 首轮两次超时，第二轮成功 / Two timeouts, then success | 延长超时，单连接，间隔至少 3 秒 / Allow longer timeouts, one connection and at least three seconds between requests. |
| Heise, t3n, Stack Overflow mcp / llm-agent | 四个地址两轮均为 404 / Four URLs returned 404 in both runs | 重新核对官方订阅地址，暂用 The Decoder 和 langchain / Verify feed URLs. Use The Decoder and langchain meanwhile. |
| GDELT | 首轮两次 TLS 超时，第二轮两次 429 / Two TLS timeouts followed by two rate limits | 按 Retry-After 退避，显示缓存时间 / Respect Retry-After and show cache age. |
| EPO OPS | 两轮均为 403 / Anonymous requests denied twice | 需人工注册并配置 OAuth / Manual registration and OAuth required. |

**只有需要专利数据时才需人工操作。** 在 EPO 门户注册并验证邮箱，登录后在 My Apps 创建应用，将 Consumer Key 和 Consumer Secret 保存到本地密钥配置或 CI Secrets。通过 OAuth 获取访问令牌，再复测专利检索。项目可使用环境变量 EPO_CONSUMER_KEY 和 EPO_CONSUMER_SECRET。

**Manual action is needed only for patent access.** Register and verify email in the EPO portal, create an app under My Apps, store its consumer key and secret locally or in CI Secrets, obtain an OAuth token and repeat the patent query. Suggested environment variables are EPO_CONSUMER_KEY and EPO_CONSUMER_SECRET. [EPO OPS](https://www.epo.org/en/searching-for-patents/data/web-services/ops)

GitHub、HF、NVD 在本次采样中均可匿名使用。若提高采集频率，可按需配置只读 GitHub Token、HF Token 或 NVD API Key。凭据保留在服务端。

GitHub, HF and NVD worked anonymously in this sample. For higher traffic, consider a read-only GitHub token, HF token or NVD API key. Keep credentials server-side. [GitHub limits](https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api) · [NVD key](https://nvd.nist.gov/developers/request-an-api-key) · [arXiv terms](https://info.arxiv.org/help/api/tou.html)

<a id="integration"></a>

## 5. 两小时实施建议 / Two-hour integration plan

| 时间 / Time | 交付与验收 / Deliverable and check |
| --- | --- |
| 0–30 min | 读取分类快照，打通 HF 论文、GitHub 和 HN。每条保留来源链接。 / Load snapshots for HF papers, GitHub and HN. Preserve source links. |
| 30–60 min | 用论文 ID、仓库 URL 和包名建立关联。仅关键词命中时标为主题相关。 / Join by paper ID, repository URL and package name. Label keyword-only matches as topical. |
| 60–95 min | 展示讨论、发版、下载量和证据链接。缺摘要时显示字段缺失。 / Show discussion, releases, downloads and evidence links. Label missing descriptions. |
| 95–120 min | 验证每日更新、重复运行去重和单源失败回退。记录 IBM Bob 实际贡献。 / Verify daily refresh, deduplication and fallback. Document actual IBM Bob contributions. |

建议统一保存 source、source_id、url、published_at、fetched_at、text_type、text、metrics、links。区分原始摘要、模型生成摘要、帖子正文和包简介。按日保存累计 Star 与下载窗口，积累足够历史后再比较相邻两周。来源失败时保留上次成功时间。

Suggested common fields are source, source_id, url, published_at, fetched_at, text_type, text, metrics and links. Distinguish original abstracts, generated summaries, post bodies and package descriptions. Persist daily star totals and download windows. Compare consecutive weeks once sufficient history exists. Retain the last successful timestamp during outages.

## 6. 数据与复现 / Data and reproduction

报告基于两轮已保存的响应。表内链接保留查询参数，重新请求时结果可能变化。分类包的 index.json 列出请求时间、字段和状态。各文件的 records 保存返回记录，XML 已转换为 JSON。OSV 的 POST 请求体记录在 request_body。自定义 RSS 可复用同一解析器，需另行提供订阅地址。

This report uses two saved runs. Linked requests preserve query parameters. Live responses may change. The archive index.json lists timestamps, fields and statuses. Each records array holds returned entries, with XML converted to JSON. The OSV POST payload is stored in request_body. Custom RSS can reuse the parser once a feed URL is supplied.

第一轮日志、分类数据和离线预览未随仓库发布（含抓取的全文）。 / The probe log, data archive and offline preview are not published (they contain scraped full text).
