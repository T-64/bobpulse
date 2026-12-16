# BobPulse — Pitch Script (EN / ZH)

---

## English Version (~4 min, Spoken Script)

### 1. Problem (30s)
Imagine you’re an AI developer at IBM or TWT. Every morning in Agentic AI, hundreds of new papers and thousands of GitHub repos drop. If you only check Hacker News or star counts, you can’t tell what is genuinely gaining engineering traction versus what’s just loud discussion or keyword hype.

### 2. One-Liner (15s)
**BobPulse** is a daily-updated trend radar that tells you what is truly gaining momentum in your specific AI subfield — and proves it with verified, cross-source evidence.

### 3. Live Demo (2:00)
- **[Point to top bar: Updated Daily]** Let’s look at today’s dashboard. Right now, **Browser Agents** show strong *substance* momentum — new GitHub repositories are up **52% over their own daily baseline**, backed by matching papers and package activity.
- **[Click MCP to contrast]** Compare that with **MCP** today. MCP’s ecosystem is massive, **but against its own baseline**, new research actually dropped today, while Hacker News spiked — people showing off new MCP servers. **Discussion is running ahead of research.** Discussion volume does not equal technical momentum.
- **[Open Evidence Panel]** Now look at the evidence panel. Not every API hit is real. **IBM Bob inspected the API metadata — repo READMEs, paper abstracts, and RSS summaries — and crossed out two content-farm and keyword-collision repos**, leaving only genuine engineering signals.
- **[Switch filter to "My Focus: Agent Memory"]** Finally, an engineer working on memory doesn’t want generic AI news. Switching to **Agent Memory** filters the entire radar and daily brief down to just their domain.

### 4. Three Innovations (45s)
First, **each topic is measured against its own baseline** — with smoothing for small samples — so a fast-accelerating niche framework surfaces immediately instead of getting buried under giant projects.  
Second, **we separate Substance from Discussion Buzz and reward cross-source resonance**. That’s how connecting multiple sources creates real added value instead of just stacking charts.  
Third, **statistics discover signals; Bob verifies signals**. Formulas stay 100% reproducible, while Bob eliminates keyword collisions and SEO spam repos.

### 5. How We Used IBM Bob (35s)
We used Bob at two levels.  
During **development**, Bob helped us build our compliant API connectors and interactive dashboard end-to-end inside a two-hour sprint.  
Inside the **daily pipeline**, we run `bob run` in headless mode to verify evidence metadata and write the developer brief. We ran Bob twice on the same evidence, and its judgment on borderline repos changed between runs. That shaped our core architecture: **scores always come from a reproducible formula; Bob never changes a score — it verifies, and writes a reason for every link, so a human can audit it.**

### 6. Compliance, Daily Updates & Extensibility (15s)
Every source uses official public APIs or permitted RSS metadata — `robots.txt` checked, zero unauthorized HTML scraping — refreshed automatically by a daily scheduled pipeline. Adding a new data source or switching to another AI track takes a single config entry. Thank you.

---

## 中文版（约 4 分钟，现场逐字稿）

### 1. 痛点（30 秒）
假设你是 IBM 或 TWT 的 AI 开发者。在 Agentic AI 领域，每天都会冒出几百篇论文、几千个新仓库。光看社区热帖或总 Star 数，你根本分不清哪些方向真正在工程上升温，哪些只是吵得凶或者蹭热词。

### 2. 一句话定义（15 秒）
**BobPulse** 是一套每日自动更新的趋势雷达：每天花三分钟，告诉你**你的细分领域里谁在真正升温，以及核验过的跨源证据是什么**。

### 3. 现场演示（2 分钟）
- **【指一下右上角 Updated Daily】** 看今天的看板：**Browser Agents** 处于“实质升温”——今天新增相关 GitHub 仓库比它自己的日常基线高出 **52%**，同时有论文和发版支撑。
- **【切到 MCP 对比】** 再对比今天的 **MCP**：它的总盘子依然很大，但**和它自己的基线比**，今天新论文反而下降了，唯独 Hacker News 暴涨，大家在晒自己做的 MCP 服务器。**讨论跑在了研究前面**。讨论多，不等于技术真在升温。
- **【点开证据面板】** 再看右侧证据面板：搜出来的信号不全是真的。**Bob 逐条读了官方 API 拉回来的仓库 README、论文摘要和 RSS 元数据，直接划掉了 2 个蹭关键词的内容农场仓库**，只把真信号留给开发者。
- **【切到“我的领域：Agent Memory”】** 最后，切到 **“我的领域：Agent Memory”**——做记忆模块的工程师只看自己板块的异动和简报，不被无关热点打扰。

### 4. 三个创新点（45 秒）
第一，**和自己比**：每个方向对比自身历史基线算加速度（并做了小样本平滑），小框架突然起势也能立刻浮现，不会被大项目的存量压住。  
第二，**实质与热度正交拆开，再看多源共振**：把论文、代码、包下载和社区讨论连起来交叉印证，这是“连接多个数据源产生附加价值”最直接的体现。  
第三，**统计发现信号，Bob 核验信号**：数学公式保证打分 100% 可复现，Bob 专门负责抓撞词和刷量仓库。

### 5. IBM Bob 用在哪（35 秒）
我们在两层用了 Bob：  
**开发上**，靠 Bob 并行推进合规数据连接器和前端交互，2 小时内跑通全栈闭环；  
**流水线上**，我们用 `bob run` 无头模式作为每日流水线的一步，读取 API 元数据做证据核验并生成简报。我们用同样的证据跑了两次 Bob，它对边界案例的判断前后会变。这个真实观察定下了我们的架构原则：**分数永远由公式算、可以复现；Bob 不改分数，只做核验，并给每条证据写下理由，人可以审核**。

### 6. 合规、每日更新与扩展（15 秒）
全链路只用官方公开 API 和合规 RSS 元数据，逐一核验过 `robots.txt`，零违规网页爬取；通过每日定时流水线自动更新。新增一个数据源或切换到其他 AI 赛道，只需要在配置里加一项。谢谢！
