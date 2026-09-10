# TrendTide V4 项目说明

项目名称：观潮 / TrendTide  
项目代号：`CHAOXUN-V4` / 潮寻 V4  
项目类型：出海长尾工具词挖掘器  
当前阶段：个人极简版

## 1. 项目定位

TrendTide V4 从 V3 的“企业级机会工作台”退回到“个人极简长尾狙击枪”。

V4 不追求覆盖更多数据源，也不维护团队协作状态。它服务于一个非常具体的夜间工作流：

> 手动运行一个入口脚本，在 10 分钟内得到 Top 5 适合独立建站的工具词，并直接产出 Next.js 建站三件套。

所谓建站三件套，是指：

- 建议 URL Slug
- SEO Title 与唯一 H1
- 核心计算逻辑、公式或伪代码

## 2. 奥卡姆原则

V4 的架构原则：

- 只保留直接服务建站的功能。
- 只接入高 ROI 免费数据源。
- 只在规则粗筛后调用 AI。
- 只输出一个清爽 Markdown 文件。
- 宁可漏掉机会，也不为低意图词、短命热点和多源验证维护复杂系统。

## 3. 裁撤范围

V4 已删除或从主流程移除以下模块：

| 模块 | V3 用途 | V4 处理 |
|---|---|---|
| HN Algolia | 社区讨论验证 | 删除 |
| Product Hunt RSS | 产品热度验证 | 删除 |
| GitHub Trending | 开发者热度验证 | 删除 |
| Sitemap 解析 | 大站新增 URL 验证 | 删除 |
| Webhook notifier | 飞书 / Notion / 通用推送 | 删除 |
| status_cli | 状态修改与多人协作 | 删除 |
| SQLite history_store | 历史机会库 | 删除 |
| Dashboard | 静态机会看板 | 删除 |
| report_analyzer | 导出后二次报告分析 | 删除 |
| xlsx/json/html 导出 | 多格式重复导出 | 删除，仅保留 Markdown |

## 4. V4 主流程

```text
Seed Words
  -> Google Autocomplete
  -> Google Trends Rising (CA/AU/NZ/GB/US)
  -> 本地缓存 checkpoint
  -> 工具意图粗筛
  -> 黑名单硬过滤
  -> Top 10 LLM 建站交付包
  -> Top 5 Markdown 输出
```

对应文件：

```text
src/trendtide/orchestration/pipeline.py
```

## 5. 核心模块

### 5.1 词根库

文件：

```text
src/trendtide/core/seed_words.py
```

词根下沉为自带应用场景的复合词，避免继续用泛词扫红海。

当前核心词根包括：

- pregnancy calculator
- age calculator
- ratio calculator
- sleep calculator
- cost calculator
- size chart converter

已删除泛类词根：

- humanizer
- scanner
- formatter
- generic converter

`get_seed_words()` 会跨类别均匀采样，避免单类词根吃完扫描额度。

### 5.2 Google Autocomplete

文件：

```text
src/trendtide/core/auto_complete.py
```

职责：

- 基于 seed 扩展 Google 下拉联想词。
- 控制每个 seed 的联想词上限。
- 失败时跳过当前 query，不中断主流程。

### 5.3 Google Trends

文件：

```text
src/trendtide/core/trend_crawl.py
```

职责：

- 读取最近 7 天 Rising 查询。
- 默认跑 `CA + AU + NZ + GB + US`。
- 命中 429 时冷却并跳过当前地区剩余批次。

### 5.4 本地断点缓存

文件：

```text
src/trendtide/orchestration/pipeline.py
```

默认缓存：

```text
data/trendtide_v4_cache.json
```

缓存粒度是 seed + GEO 集合 + Trends timeframe。每个 seed 完成后写入：

- autocomplete keywords
- rising trends
- 实际 GEO 与 timeframe
- complete 标记

只有 GEO 与 timeframe 一致的完整缓存才会跳过；新增地区或切换时间范围会自动重新采集，避免复用不匹配的数据。

### 5.5 规则粗筛

文件：

```text
src/trendtide/core/filter_v1.py
src/trendtide/core/cleaning.py
src/trendtide/core/rules.py
```

保留工具意图词，例如：

```text
calculator
generator
converter
tracker
tool
chart
formula
checker
validator
formatter
extractor
solver
parser
scanner
analyzer
```

硬词数规则：

```text
len(keyword.split()) >= 3
```

任何只有 1-2 个单词的候选词都会在规则层直接剔除。普通单兵不碰短词红海。

硬过滤类型：

- 娱乐八卦
- 新闻事件
- 大选政治
- 影视剧综
- 游戏答案
- 兑换码
- 盗版破解
- 彩票天气等低建站价值词

## 6. AI 输出模板

文件：

```text
src/trendtide/services/ai_analysis.py
```

AI 只接收粗筛后的 Top 10。Prompt 的职责不是写市场报告，而是生成建站交付件。

每条 JSON 必须包含：

```json
{
  "keyword": "dog pregnancy calculator",
  "suggested_slug": "/dog-pregnancy-calculator",
  "seo_title": "Dog Pregnancy Calculator",
  "seo_h1": "Dog Pregnancy Calculator",
  "core_logic": "Inputs: mating date. Process: add 63 days as estimated due date, show an expected window from day 58 to day 68. Output: due date, date range, and assumptions."
}
```

AI 硬约束：

- 不写宏观市场建议。
- 不编造搜索量、CPC、收入、竞品。
- 不输出 Markdown 代码块。
- 公式不确定时，用自然语言伪代码描述输入、处理、输出。
- LLM 失败时使用本地 fallback delivery pack。

## 7. 输出

文件：

```text
src/trendtide/output/export_list.py
```

每次运行只生成一个 Markdown：

```text
reports/<YYYY-MM-DD>/<HH-MM-SS>/<HH-MM-SS>_trendtide_v4_top_tools.md
```

字段：

| 字段 | 说明 |
|---|---|
| Keyword | 关键词，带 Trends 复核链接 |
| Score | 内部机会分 |
| GEO | 命中地区 |
| Slug | 建议 URL 路径 |
| SEO Title | 页面 title |
| H1 | 页面唯一 H1 |
| Core Logic / Formula | 核心逻辑、公式或伪代码 |
| Links | 域名检查与 Trends 复核 |

## 8. 配置项

核心配置位于：

```text
src/trendtide/config/settings.py
```

推荐 `.env`：

```env
AI_API_KEY="your-api-key"
AI_BASE_URL="https://api.deepseek.com"
AI_MODEL="deepseek-chat"
CHAOXUN_AI_ENABLED=true
CHAOXUN_AI_TIMEOUT_SECONDS=20
CHAOXUN_AI_MAX_RETRIES=1
CHAOXUN_AI_ANALYSIS_TOP_N=10
CHAOXUN_AI_PROGRESS_ENABLED=true

CHAOXUN_SEED_LIMIT=8
CHAOXUN_AUTOCOMPLETE_LIMIT=10
CHAOXUN_AUTOCOMPLETE_TIMEOUT_SECONDS=4
CHAOXUN_AUTOCOMPLETE_RETRIES=2

CHAOXUN_TREND_REGION=core
CHAOXUN_TREND_GEOS="CA,AU,NZ,GB,US"
CHAOXUN_TREND_TIMEFRAME="now 7-d"
CHAOXUN_TREND_SLEEP_SECONDS=1.5
CHAOXUN_TREND_429_COOLDOWN_SECONDS=60
CHAOXUN_TREND_REQUEST_RETRIES=2
CHAOXUN_TREND_REQUEST_BACKOFF_FACTOR=0.5
CHAOXUN_MIN_RISING_VALUE=1
CHAOXUN_TRENDS_ENABLED=true

CHAOXUN_CACHE_PATH="data/trendtide_v4_cache.json"
CHAOXUN_REPORT_TOP_N=5
```

## 9. 依赖

`pyproject.toml` 仅保留：

```text
openai
pytrends
python-dotenv
requests
```

已移除：

```text
openpyxl
```

## 10. 目录结构

```text
trendtide/
  README.md
  PROJECT.md
  pyproject.toml
  uv.lock
  scripts/
    run_daily.ps1
  src/
    main.py  # 兼容入口
    trendtide/
      cli/
        run_cli.py
      config/
        settings.py
      core/
        auto_complete.py
        cleaning.py
        filter_v1.py
        keyword_matching.py
        rules.py
        seed_words.py
        seo_metrics.py
        trend_crawl.py
      orchestration/
        pipeline.py
      output/
        artifacts.py
        export_list.py
      services/
        ai_analysis.py
  tests/
```

## 11. 运行方式

安装依赖：

```bash
uv sync
```

运行：

```bash
uv run trendtide
```

指定地区：

```bash
uv run trendtide --geos CA,AU,NZ,GB,US
```

每日脚本：

```powershell
.\scripts\run_daily.ps1
```

## 12. 当前限制

- Google Autocomplete 和 Google Trends 可能受网络、地区和限流影响。
- Google Trends Rising 不等于真实搜索量，只能做机会发现信号。
- 本地 JSON 缓存按 seed、GEO 与 timeframe 标记完成，不做长期趋势数据库或自动 TTL 刷新。
- AI 输出是建站草案，不是事实来源；公式类工具仍需人工复核。
- V4 不做团队协作、Webhook、看板、外部社区验证和多格式报表。

## 13. 推荐使用流程

1. 每晚运行一次主脚本。
2. 打开当天 Markdown。
3. 只看 Top 5。
4. 对最有工具意图的 1 个词查 SERP 和域名。
5. 把 Slug、Title、H1、Core Logic 放进 Next.js 页面。
6. 做完即停，避免把工具重新膨胀成工作台。
