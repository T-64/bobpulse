# IBM Bob 使用记录

每次用 Bob 记一行：时间、怎么用的、做了什么、结果。

| 时间 | 方式 | 做了什么 | 结果 |
| --- | --- | --- | --- |
| 2026-12-10 15:06 | `bob run`（Bob Shell 2.1.0，headless，agent 模式） | 按 `prompts/bob_insights.md` 读 `data/latest.json`，打开 3 个升温实体的 15 条证据网页（GitHub、PyPI、arXiv、HN），逐条判断是否相关，给出 verdict，写每日简报 | 85 秒跑完，输出符合契约。问题：把 12-10 的发版当成 12-09 升温的原因；把疑似刷量的仓库判为相关 |
| 2026-12-10 15:10 | `bob run`，提示词加了两条规则 | 规则 1：不能引用 `window.cur` 之后发生的事；规则 2：自动生成或刷量的仓库算不相关 | 日期因果正确（改为引用 12-08 的 v1.3.0）；识别出 1 个"几乎一模一样的重复仓库"。真实输出：`docs/examples/bob_insights.example.json` |
| 2026-12-10 15:25 | `bob run`，数据换成 algo 0.3 重算后的 | Bob 按新状态挑出 browser-agent、crewai、mcp | 识别出 2 个内容农场仓库（"带付费下载链接"）和 1 个空仓库，日期因果正确。真实输出：`docs/examples/bob_insights.example.json` |
| 2026-12-10 16:09 | `bob run --format stream-json`，同一份数据重跑并录下完整追溯 | 34 次工具调用：先查 4 个站点的 robots.txt，打开 16 个证据页，按 HN 的 crawl-delay 主动 sleep 30 秒；173 秒，花费 5.17（超过 5 的上限，但输出已写完） | 和看板那次相比，两条边界证据判断翻转：`crewai_tutorial` 上次划掉、这次保留；`awesome-design-for-agents` 上次保留、这次划掉。追溯：`data/bob_trace.json`，回放：`web/trace.html` |
| 2026-12-10 全天 | Bob IDE（队友开发时使用） | 开发过程中向 Bob 征求设计建议，并让 Bob 写了一部分基础代码和脚手架 | 具体对话在队友的 Bob IDE 里，未导出到仓库 |

## 观察（可用于 pitch）
- **两次运行对同一批证据的判断不完全一致**：第一次判定设计资源仓库不相关，第二次判定相关。这正是我们让 Bob **核验、不打分**的原因：分数由公式算，可复现；Bob 负责回答"这是真信号还是撞词"。
- Bob 发现的问题是关键词统计发现不了的：GitHub 新仓库里混着批量生成的仓库，Bob 打开网页就能认出来。
