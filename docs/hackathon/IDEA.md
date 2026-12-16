# 选题与头脑风暴 (Idea & Scope)

## 1. 赛题 / Track
- **赛道**：Agentic AI（2026-12-10 定；理由：公开数据最丰富）
- **评委核心关注点**：创意、完整度、IBM Bob 的使用、展示（见 `TASKS.md`）

## 1.5 数据源（2026-12-10 实测连通）

### 核心公开 API（6 个已验证，2 个待测）
| 源 | 信号 | 接口 | 实测 | 合规 / 限流 |
| --- | --- | --- | --- | --- |
| arXiv | 研究热度 | `export.arxiv.org/api/query` | ✅ "agentic" OR "LLM agent" 共 ~8.9 万篇，当天有新论文 | `robots.txt` 禁止网页爬取，但官方 API 明确允许；≤1 请求/3 秒 |
| GitHub | 代码落地 | `api.github.com/search/repositories` | ✅ `topic:ai-agents` 共 ~32 万仓库 | 官方 API；未认证 10 次/分钟搜索，带 token 30 次/分钟 |
| Hacker News | 社区讨论 | `hn.algolia.com/api/v1` | ✅ 但关键词 "agent" 噪声大，需更精确的查询词 | 官方 API |
| Hugging Face | 模型 / 论文 | `huggingface.co/api/models`、`/api/daily_papers` | ✅ daily_papers 不按主题，要自己按关键词过滤 | 官方 API |
| PyPI Stats | 真实采用量 | `pypistats.org/api/packages/<pkg>/recent` | ✅ 周下载：mcp 9800 万、langgraph 1520 万、openai-agents 440 万、crewai 58 万、smolagents 17 万、autogen-agentchat 13 万 | 官方 API；数据按天更新 |
| MCP Registry | 生态扩张 | `registry.modelcontextprotocol.io/v0/servers` | ✅ | 官方 API |
| GDELT 2.0 | 全球产业新闻 | `api.gdeltproject.org/api/v2/doc/doc` | 待测 | 免费开源，无需 Key，每 15 分钟更新 |
| npm Stats | JS 生态采用量 | `api.npmjs.org/downloads/point/last-week/<pkg>` | 待测 | 官方 API，完全免费 |

详细说明见 `docs/research/DATA_SOURCES.md`。

### 1.6 创新差异化视角：全球 AI 机构 GitHub 组织追踪

> **策略**：在现有 GitHub API + HF API + arXiv API 基础上，叠加机构组织过滤层，零额外 API 接入成本，实现「全球 Agentic AI 生态地缘分布」独特视角。

#### 🇨🇳 中国机构
| 公司/机构 | GitHub 组织 | 代表 Agentic AI 项目 | HF 组织 ID |
| --- | --- | --- | --- |
| MiniMax | `MiniMaxAI` | MiniMax-M1（MoE 推理模型）、Hailuo | `MiniMaxAI` |
| 阿里 Qwen（千问） | `QwenLM` | Qwen-Agent、Qwen3 系列 | `Qwen` |
| DeepSeek | `deepseek-ai` | DeepSeek-R1、DeepSeek-V3 | `deepseek-ai` |
| 字节跳动 | `bytedance-research` | UI-TARS（GUI Agent）、Seed-Thinking | `bytedance-research` |
| 智谱 AI（清华） | `THUDM` | CogAgent、GLM-4 | `THUDM` |
| 阿里 ModelScope | `modelscope` | AgentScope（多智能体框架） | `modelscope` |
| 华为 | `huawei-noah` / `mindspore-ai` | MindSpore、PanGu | — |
| 腾讯 | `Tencent` / `TencentARC` | HunyuanDiT、混元大模型 | `tencent` |
| 快手 | `KwaiVGI` | LivePortrait、Kling 相关 | — |
| 百川智能 | `baichuan-inc` | Baichuan4 | `baichuan-inc` |

**arXiv 中国附属机构过滤词**：`affiliation:(Alibaba OR Tsinghua OR Peking OR ByteDance OR DeepSeek OR Huawei OR Tencent OR Baichuan OR MiniMax OR Zhipu)`

#### 🇺🇸 美国 AI 巨头
| 公司 | GitHub 组织 | 代表 Agentic AI 项目 | HF 组织 ID |
| --- | --- | --- | --- |
| OpenAI | `openai` | openai-agents-python、evals | `openai` |
| Anthropic | `anthropic-ai` | anthropic-sdk-python、Model Spec | `anthropic` |
| Google DeepMind | `google-deepmind` | Gemini Agent、AlphaCode 2 | `google` |
| Microsoft Research | `microsoft` | AutoGen、Semantic Kernel、TinyTroupe | `microsoft` |
| Meta AI | `facebookresearch` / `meta-llama` | LlamaStack（Agent 框架）、Llama 3 | `meta-llama` |
| LangChain | `langchain-ai` | LangGraph、LangChain | `langchain-ai` |
| Hugging Face | `huggingface` | smolagents、transformers-agents | `huggingface` |
| Cohere | `cohere-ai` | cohere-toolkit（RAG Agent） | `Cohere` |
| AWS / Amazon | `aws` / `awslabs` | multi-agent-orchestrator | — |
| NVIDIA | `NVIDIA` | NeMo-Guardrails、NIM Agent | `nvidia` |

#### 🇪🇺 欧洲本土
| 公司/机构 | GitHub 组织 | 代表项目 | 国家 | HF 组织 ID |
| --- | --- | --- | --- | --- |
| **Aleph Alpha** ⭐ | `Aleph-Alpha` | Pharia（企业级 Agent 底座） | 🇩🇪 德国（海德堡） | `Aleph-Alpha` |
| LAION | `LAION-AI` | Open-Assistant（对话智能体） | 🇩🇪 德国 | `laion-ai` |
| Mistral AI | `mistralai` | Mistral-7B、Mistral Agent API | 🇫🇷 法国 | `mistralai` |
| Kyutai | `kyutai-labs` | Moshi（实时语音智能体） | 🇫🇷 法国 | `kyutai` |
| Stability AI | `Stability-AI` | StableLM、Stable Diffusion | 🇬🇧 英国 | `stabilityai` |
| H2O.ai | `h2oai` | h2oGPT、LLM Studio | 🇦🇹 奥地利 | `h2oai` |
| TII | `tiiuae` | Falcon 系列 | 🇦🇪 UAE/欧洲团队 | `tiiuae` |

> ⭐ **Aleph Alpha** 是赛事主办地德国本土代表性 AI 公司，对德国评审有天然共鸣，优先追踪其 GitHub 活跃度与 HF 模型发布节奏。

**arXiv 欧洲机构过滤词**：`affiliation:(Mistral OR "Aleph Alpha" OR LAION OR Kyutai OR "Stability AI" OR "H2O" OR "Max Planck" OR ETH OR EPFL OR "Oxford" OR "Cambridge")`

#### 排除的中文渠道（合规原因）
| 渠道 | 原因 |
| --- | --- |
| 微信公众号（量子位等） | 无官方 API，`robots.txt` 禁止，违反微信开发者协议 |
| CSDN 论坛 | ToS 禁止未授权批量抓取，信号质量差（SEO 噪声高） |
| 微博开放 API | 申请需企业资质，周期超出黑客松时间窗口 |

## 2. 最终选定方案 — BobPulse AI Radar

> **一句话**：帮助 IBM 与 TWT 的 AI 开发者每日 3 分钟内区分「真正技术突破」与「媒体泡沫」的跨源趋势情报仪表盘。

| 方案 | 目标用户 | 核心痛点 | IBM 技术结合点 | 24-48h 可行性 |
| --- | --- | --- | --- | --- |
| **BobPulse AI Radar** | IBM / TWT Agentic AI 开发者 | 多源信号噪声高、论文与代码脱节、德国合规踩雷 | IBM Bob（开发底座）+ IBM Granite 4.0（语义打标）+ watsonx.ai | ✅ 高（官方 API 全通、架构轻量） |

## 3. MVP 边界
> 黑客松第一原则：**先做出能跑通的端到端核心 Demo，再加锦上添花的功能。**

- **Must Have（演示必须跑通）**：
  - [ ] 多源数据拉取（arXiv、GitHub、HN、HF、PyPI Stats、MCP Registry、GDELT）
  - [ ] 跨源实体链接 + Momentum Score 动量算法
  - [ ] IBM Granite 生成每日双视角（IBM View / TWT View）简报
  - [ ] 交互式仪表盘：Hype vs. Substance 象限图 + 跨源证据图谱
  - [ ] 每日自动更新机制（外部 Cron + GitHub Actions workflow_dispatch）
  - [ ] EU AI Act Art. 50 透明徽章与数据源合规标注

- **Nice to Have（有时间再做）**：
  - [ ] 30 天脉冲矩阵 + Time-Travel 日期滑块（历史回放）
  - [ ] 自定义 RSS 导入：用户粘贴任意 RSS/Atom URL，自动纳入动量计算（演示"可扩展性"的杀手锏）
  - [ ] npm Stats 双轨对比（JS 生态 vs Python 生态框架采用速度）
  - [ ] Stack Overflow Tag RSS（工程落地摩擦度信号）
  - [ ] 德语区 RSS 增强（The Decoder / Heise / t3n）
  - [ ] NIST NVD CVE 安全漏洞追踪
  - [ ] Bob IDE 内直接 MCP 对话查询仪表盘数据（FastMCP Server）

- **Out of Scope（明确不做，避免范围蔓延）**：
  - Reddit / Twitter / LinkedIn 任何爬取
  - EPO 专利数据（周频，48h 内价值低）
  - 用户账号体系 / 个性化推送
  - 付费 API 或需要企业授权的数据源
