# BOBATHON 赛题与执行清单 (Challenge & Tasks)

## 一、 赛题原文转录 (The Challenge — Official Slide)

> **Event**: BOBATHON (IBM & TWT)  
> **Title**: **Trend analysis from public internet sources**  
> *Imagine you are an AI developer at IBM or TWT and want to see daily which developments are gaining momentum in your field.*

### 1. YOUR TASK（核心任务）
- **Connect data from multiple sources** to generate added value  
  *(连接多个数据源以产生附加价值)*
  - ⚠️ **Web scraping: only what is permitted!** 
  *(网络抓取：仅限合规/允许的内容！优先使用官方公开 API、RSS 及符合 `robots.txt` / ToS 的数据源)*
- **Innovative visualization** as an interactive dashboard, updated daily  
  *(以每日更新的交互式看板呈现创新可视化)*

### 2. TOPIC: AI | Choose one use case（6 选 1 赛道）
- [*] **Agentic AI**
- [ ] **AI and Robotics**
- [ ] **Quantum Computing and AI**
- [ ] **AI Systems with respect to Security and Trust**
- [ ] **AI Systems for Autonomous Driving**
- [ ] **AI and Energy Efficiency**

### 3. JUDGING CRITERIA（评分标准）
1. **Creativity of the solution**（方案创意性：跨源关联的增值洞察 + 可视化创新度）
2. **Scope of the solution**（方案完整度：多源采集 → 每日更新机制 → 分析处理 → 交互看板闭环）
3. **Use of IBM Bob**（IBM Bob 的使用：*Where did you use Bob? How did it help you?*）
4. **Presentation**（现场展示与演讲逻辑）

---

## 二、 黑客松执行清单 (Timeline & Action Items)

### 阶段 1：选题与架构敲定（当前阶段）
- [x] 创建 GitHub 远程仓库并推送初始骨架 (`https://github.com/T-64/ibm-hackathon`)
- [x] 记录官方赛题与评分标准
- [*] 从上方 6 个 AI Use Case 中敲定最终 1 个赛道（同步到 `docs/IDEA.md`）
- [ ] 选定 3–4 个 **100% 合规公开数据源**（如 arXiv API、GitHub API、Hacker News Algolia API、Hugging Face API、PyPI Stats、NVD/CVE 等）并验证连通性
- [ ] 定义“多源融合附加价值”指标（如动量增速 Momentum Score、Hype vs. Code 转化率、跨源关联图谱）
- [ ] 建立 **IBM Bob 使用记录**（全程记录在哪些环节用了 Bob、省了多少时间、解决了什么问题，供最终 Pitch 展示）

### 阶段 2：数据管线与每日更新机制（核心后端）
- [ ] 实现多源数据拉取与标准化清洗模块
- [ ] 实现每日定时更新机制（Daily Cron / GitHub Actions / 一键刷新增量管道）与本地缓存兜底
- [ ] 实现 AI 趋势聚类、跨源关联与每日简报生成逻辑

### 阶段 3：创新交互可视化看板（核心前端）
- [ ] 搭建交互式主视图（拒绝单一折线图：如动态趋势雷达/星图、跨源信号传导流、时间轴回放）
- [ ] 标注数据源合规说明（Permitted Sources / API Compliance 标识）与每日更新时间戳
- [ ] 接入真实数据联调，打磨视觉与交互流畅度

### 阶段 4：封板与演示准备（截止前 2–3h）
- [ ] 冻结主分支，准备稳定的演示数据集（防止现场 API 限流）
- [ ] 录制高清兜底 Demo 视频放到 `assets/`
- [ ] 整理 **Use of IBM Bob** 专项展示页（Where & How Bob helped us）
- [ ] 完成 `docs/PITCH.md` 并完整计时彩排至少 2 次
