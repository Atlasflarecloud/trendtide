# 观潮 TrendTide 机会工作台项目说明

项目名称：观潮 / TrendTide  
项目代号：CHAOXUN-V3 / 潮寻 V3  
项目类型：出海新词机会自动化挖掘工具  
当前阶段：V3 轻量机会工作台

## 1. 项目背景

出海独立站、AI 工具和小型 SaaS 项目的早期机会，往往来自用户刚刚开始搜索、但还没有被大量网站满足的新需求。

传统需求调研通常依赖人工反复执行以下动作：

- 打开 Google 搜索框，输入词根，看下拉联想词。
- 打开 Google Trends，筛选最近 7 天的 Rising 飙升词。
- 判断关键词是否是新词、是否只是短期热点。
- 分析用户真实需求、产品形态和是否值得抢先做站。
- 手动整理 Excel，形成可执行的机会清单。

观潮 TrendTide V3 的目标，是把这套高频、重复、但很有价值的调研流程自动化，并进一步沉淀为一个轻量机会工作台：既能发现新词，也能记录历史、追踪状态、生成看板和推送高优先级机会。
当前默认趋势区域已收敛到 `core`，实际只跑 `GB + US`，优先保证数据质量而不是覆盖更多国家。
在此基础上，V3 还增加了“报告二次分析”阶段：先爬取并导出机会清单，再对生成的 CSV / XLSX 做第二轮 LLM 或本地分析，把原始机会整理成更接近决策层的结论。

## 2. 产品定位

观潮是面向出海独立站、AI 工具创业者和独立开发者的「新词机会工作台」。

V3 解决三个核心问题：

> 每天自动发现 Google 上正在飙升、可能还没有被充分满足的新需求关键词，并输出可直接用于建站、做工具或写内容的机会清单。

> 对高分关键词补充 HN / Product Hunt / GitHub Trending / Sitemap 外部证据，判断它是短期热词、真实痛点，还是值得继续抢先做站的蓝海机会。

> 把每天发现的机会沉淀到本地历史库，支持状态追踪、静态看板和 Webhook 推送。

## 3. 核心原则

- 只做新词机会，不做老词竞争分析。
- 只保留高 ROI 免费数据源：Google Autocomplete 和 Google Trends。
- 增强层只使用免费公开信号：HN Algolia、Product Hunt Feed、GitHub Trending、公开 Sitemap。
- 时间范围固定为最近 7 天，优先关注 Rising 飙升词。
- 以内置高纯度词根库驱动扫描，减少多义泛词噪音。
- AI 只做需求解释和判断辅助，不编造搜索量、收入、竞品数据。
- 输出必须能直接支持下一步动作：查域名、看搜索结果、做页面或工具。

## 4. V3 功能范围

### 4.1 内置词根库

系统内置高纯度工具意图词根种子库，用于驱动每天的关键词扫描。

对应文件：

```text
src/core/seed_words.py
```

### 4.2 Google 下拉联想采集

系统会基于词根自动执行三类扩词方式：

- 词根后空格，例如 `ai `
- 词根前空格，例如 ` ai`
- 多词词根中间空格变体，例如 `product  photo`

对应文件：

```text
src/core/auto_complete.py
```

### 4.3 Google Trends 7 天 Rising 抓取

系统会将词根和联想词送入 Google Trends，并固定读取最近 7 天的 Rising 飙升词。

对应文件：

```text
src/core/trend_crawl.py
```

### 4.4 新词过滤与机会评分

系统会对 Trends 返回结果做去重、过滤和评分。

当前评分参考因素：

- Rising 涨幅
- 是否同时来自 Google 联想信号
- 搜索意图类型
- 是否具有工具化或内容化落地空间

对应文件：

```text
src/core/filter_v1.py
```

### 4.5 AI 需求解析

AI 会对每个候选关键词输出：

- 搜索意图
- 用户真实需求场景
- 是否可能是短期热点
- 站点 / 工具 / 内容落地建议
- 今日验证动作
- 变现方式
- 优先级

对应文件：

```text
src/services/ai_analysis.py
```

### 4.6 机会清单导出

系统会输出多种格式，方便查看、归档和二次处理。

输出格式：

- `.xlsx`
- `.csv`
- `.json`
- `.html`

对应文件：

```text
src/output/export_list.py
```

### 4.7 外部信号验证

系统会对高分机会词追加轻量验证：

- Hacker News 最近文章信号
- Product Hunt 最新产品信号
- GitHub Trending 开发者热度信号
- 配置的大站 Sitemap 新增 URL 信号

对应文件：

```text
src/services/v2_signals.py
```

### 4.8 历史数据库与状态追踪

系统会把每次发现的机会写入本地 SQLite 数据库，记录：

- 首次发现时间
- 最近出现时间
- 出现次数
- 状态
- 备注

对应文件：

```text
src/storage/history_store.py
src/cli/status_cli.py
```

### 4.9 静态 Web 看板

系统会在每次运行后生成一个本地静态 HTML 看板，用于快速查看高分机会、需求解释、风险和链接。

对应文件：

```text
src/output/dashboard.py
```

### 4.10 Webhook 推送

系统支持把高优先级机会推送到飞书、Notion 自动化入口或其他兼容 Webhook 的服务。

对应文件：

```text
src/services/notifier.py
```

### 4.11 二次报告分析

系统在导出机会清单后，可自动对生成的报告再次分析，输出：

- `analysis_report.md`
- `analysis_report.json`

这一步适合做：

- Top 机会复筛
- 机会簇聚合
- 结合 SEO 指标做再判断
- 给后续建站或内容排期提供摘要

对应文件：

```text
src/cli/analyze_report.py
src/services/report_analyzer.py
src/core/seo_metrics.py
```

## 5. 输出字段

| 字段 | 说明 |
|---|---|
| 关键词 | Google Trends Rising 返回的新词或短语 |
| 热度涨幅 | Rising 涨幅，可能是数值或 Breakout |
| 主要国家 | 当前 Trends 查询地区 |
| 新词判定 | 是否属于 3 个月内飙升候选机会 |
| 来源词根 | 触发该机会的原始词根或查询词 |
| 机会分 | 0-100 分的内部机会评分 |
| 搜索意图 | 工具型 / 内容型 / 比较决策型 / 信息探索型 |
| 需求解释 | AI 对用户搜索动机的解释 |
| 风险 | 是否可能是短期热点或事件驱动 |
| 落地建议 | 站点 / 工具 / 内容方向 |
| 今日验证动作 | 下一步人工验证动作 |
| 变现方式 | 广告 / 订阅 / 模板售卖 / 联盟佣金等 |
| 域名检查 | NameBeta 域名检查链接 |
| 趋势复核 | Google Trends 复核链接 |
| 社区信号分 | HN / Product Hunt / GitHub Trending 命中证据的加权分 |
| 社区证据 | 外部讨论标题、链接、来源和分数 |
| Sitemap信号分 | 配置 Sitemap 中命中 URL 的加权分 |
| Sitemap证据 | 命中的 Sitemap URL 与 lastmod |
| 首次发现 | 关键词第一次进入历史库的时间 |
| 最近出现 | 关键词最近一次被扫描到的时间 |
| 出现次数 | 关键词累计出现次数 |
| 状态 | 待验证 / 已建站 / 已放弃 / 持续观察 |
| 备注 | 人工判断和下一步动作 |
| 热点标签 | 命中的短期热点关键词 |
| 热点风险分 | 短期热点降权分 |
| 优先级 | 高 / 中 / 低 |

## 6. 技术栈

### 6.1 语言与运行环境

- Python 3.11+
- uv：依赖管理与运行

### 6.2 核心依赖

| 依赖 | 用途 |
|---|---|
| pytrends | 采集 Google Trends 数据 |
| openai | 调用兼容 OpenAI SDK 的 LLM API |
| python-dotenv | 读取 `.env` 配置 |
| openpyxl | 导出 Excel 文件 |
| requests | 由 pytrends 等依赖间接使用；主项目采集层优先使用 Python 标准库 urllib |

### 6.3 外部数据源

- Google Autocomplete 公共联想接口
- Google Trends 7 天 Rising 数据
- Hacker News Algolia Search API
- Product Hunt RSS Feed
- GitHub Trending 页面
- 公开 Sitemap URL
- LLM API，例如 DeepSeek 或其他兼容 OpenAI SDK 的模型服务

## 7. 项目结构

```text
py-buniss/
  README.md
  PROJECT.md
  index.md
  pyproject.toml
  uv.lock
  reports/
  src/
    main.py
    core/
      seed_words.py
      auto_complete.py
      trend_crawl.py
      filter_v1.py
      rules.py
      seo_metrics.py
    services/
      ai_analysis.py
      v2_signals.py
      report_analyzer.py
      notifier.py
    output/
      export_list.py
      dashboard.py
      artifacts.py
    storage/
      history_store.py
    cli/
      status_cli.py
      analyze_report.py
    orchestration/
      pipeline.py
    config/
      settings.py
```

`main.py` 只负责启动，`pipeline.py` 负责串联全流程，`artifacts.py` 负责统一报告和输出文件路径。

旧版 RSS 简报模块已移除，V3 主流程使用新的 `src/services/v2_signals.py` 外部验证层。
代码里仍沿用 `v2_signals` 的历史命名，但它现在表示“外部证据验证层”，不是产品版本号。

## 8. 环境配置

在项目根目录创建或编辑 `.env`：

```env
AI_API_KEY="your-api-key"
AI_BASE_URL="https://api.deepseek.com"
AI_MODEL="deepseek-chat"
CHAOXUN_AI_ENABLED=true
CHAOXUN_AI_TIMEOUT_SECONDS=20
CHAOXUN_AI_MAX_RETRIES=1
CHAOXUN_AI_BATCH_SIZE=8
CHAOXUN_AI_ANALYSIS_TOP_N=60
CHAOXUN_AI_PROGRESS_ENABLED=true

CHAOXUN_SEED_LIMIT=8
CHAOXUN_AUTOCOMPLETE_LIMIT=10
CHAOXUN_AUTOCOMPLETE_TIMEOUT_SECONDS=4
CHAOXUN_AUTOCOMPLETE_RETRIES=2
CHAOXUN_TREND_GEO=GB
CHAOXUN_TREND_REGION=core
CHAOXUN_TREND_GEOS="GB,US"
CHAOXUN_TREND_TIMEFRAME="now 7-d"
CHAOXUN_TREND_SLEEP_SECONDS=1.5
CHAOXUN_TREND_429_COOLDOWN_SECONDS=60
CHAOXUN_TREND_REQUEST_RETRIES=2
CHAOXUN_TREND_REQUEST_BACKOFF_FACTOR=0.5
CHAOXUN_MIN_RISING_VALUE=1
CHAOXUN_TRENDS_ENABLED=true

CHAOXUN_HISTORY_ENABLED=true
CHAOXUN_HISTORY_DB_PATH="data/trendtide.sqlite3"
CHAOXUN_DASHBOARD_ENABLED=true
CHAOXUN_NOTIFY_WEBHOOK_URL=""
CHAOXUN_NOTIFY_MIN_PRIORITY="高"
CHAOXUN_BLACKLIST_KEYWORDS="lyrics,porn,torrent,crack,coupon,weather,lottery"
CHAOXUN_HOTSPOT_KEYWORDS="breaking news,viral,celebrity,actor,actress,movie,series,tv,netflix,game score,world cup,election,lawsuit,court,exam,results,trending,controversy,leak"

CHAOXUN_V2_ENABLED=false
CHAOXUN_V2_MAX_KEYWORDS=12
CHAOXUN_V2_REQUEST_TIMEOUT_SECONDS=8
CHAOXUN_V2_COMMUNITY_LIMIT=5
CHAOXUN_V2_SITEMAP_LIMIT=5
CHAOXUN_V2_SITEMAP_URLS=""
```

配置说明：

| 配置项 | 说明 |
|---|---|
| AI_API_KEY | LLM API Key，不配置时会使用本地保底分析 |
| AI_BASE_URL | LLM API 地址 |
| AI_MODEL | 使用的模型名称 |
| CHAOXUN_AI_ENABLED | 是否启用 AI 分析，设为 false 时只用本地保底分析 |
| CHAOXUN_AI_TIMEOUT_SECONDS | AI 接口单次请求超时秒数 |
| CHAOXUN_AI_MAX_RETRIES | AI 接口失败重试次数 |
| CHAOXUN_AI_BATCH_SIZE | 每次送入 AI 的机会词数量，网络慢时建议调小 |
| CHAOXUN_AI_ANALYSIS_TOP_N | 主流程里让 AI 详细分析的前 N 条机会 |
| CHAOXUN_AI_PROGRESS_ENABLED | 是否打印 AI 分析进度 |
| CHAOXUN_SEED_LIMIT | 单次扫描词根数量，试跑建议先设小 |
| CHAOXUN_AUTOCOMPLETE_LIMIT | 每批词根联想词上限 |
| CHAOXUN_AUTOCOMPLETE_TIMEOUT_SECONDS | Google 联想接口单次连接和读取超时秒数 |
| CHAOXUN_AUTOCOMPLETE_RETRIES | Google 联想接口失败重试次数 |
| CHAOXUN_TREND_GEO | Trends 查询地区，默认 GB |
| CHAOXUN_TREND_REGION | 趋势区域预设，默认 core（GB + US） |
| CHAOXUN_TREND_GEOS | Trends 查询列表，默认 GB,US |
| CHAOXUN_TREND_TIMEFRAME | Trends 时间范围，默认最近 7 天 |
| CHAOXUN_TREND_SLEEP_SECONDS | Trends 请求间隔，降低限流风险 |
| CHAOXUN_TREND_429_COOLDOWN_SECONDS | 某个 geo 命中 429 后的冷却秒数 |
| CHAOXUN_TREND_REQUEST_RETRIES | Trends 单次请求重试次数 |
| CHAOXUN_TREND_REQUEST_BACKOFF_FACTOR | Trends 请求重试退避系数 |
| CHAOXUN_MIN_RISING_VALUE | Rising 最小保留阈值 |
| CHAOXUN_TRENDS_ENABLED | 是否启用 Google Trends 采集 |
| CHAOXUN_HISTORY_ENABLED | 是否启用历史数据库 |
| CHAOXUN_HISTORY_DB_PATH | SQLite 历史库路径 |
| CHAOXUN_DASHBOARD_ENABLED | 是否生成静态 HTML 看板 |
| CHAOXUN_NOTIFY_WEBHOOK_URL | 飞书 / Notion / 通用 Webhook 地址 |
| CHAOXUN_NOTIFY_MIN_PRIORITY | 推送的最低优先级 |
| CHAOXUN_BLACKLIST_KEYWORDS | 黑名单词，命中后过滤 |
| CHAOXUN_HOTSPOT_KEYWORDS | 短期热点词，命中后降权 |
| CHAOXUN_V2_ENABLED | 是否启用外部验证层 |
| CHAOXUN_V2_MAX_KEYWORDS | 外部验证层只验证前多少个高分关键词 |
| CHAOXUN_V2_REQUEST_TIMEOUT_SECONDS | 外部验证层请求超时 |
| CHAOXUN_V2_COMMUNITY_LIMIT | 每个关键词保留的社区证据数 |
| CHAOXUN_V2_SITEMAP_LIMIT | 每个关键词保留的 Sitemap 证据数 |
| CHAOXUN_V2_SITEMAP_URLS | 逗号分隔的 Sitemap URL 列表 |
| CHAOXUN_POST_ANALYSIS_ENABLED | 是否启用导出后的二次报告分析 |
| CHAOXUN_POST_ANALYSIS_TOP_N | 二次分析时优先输入的前 N 条机会 |
| CHAOXUN_POST_ANALYSIS_METRICS_PATH | 可选 SEO 指标 CSV 路径 |

## 9. 启动方式

### 9.1 安装依赖

```bash
uv sync --no-install-project
```

### 9.2 运行需求雷达

```bash
uv run python src/main.py
```

也可以使用本地虚拟环境：

```bash
.\.venv\Scripts\python.exe src\main.py
```

### 9.3 查看输出

运行完成后，结果会生成在：

```text
reports/<YYYY-MM-DD>/<HH-MM-SS>/raw/<HH-MM-SS>_trendtide_v3_opportunities.xlsx
reports/<YYYY-MM-DD>/<HH-MM-SS>/raw/<HH-MM-SS>_trendtide_v3_opportunities.csv
reports/<YYYY-MM-DD>/<HH-MM-SS>/raw/<HH-MM-SS>_trendtide_v3_opportunities.json
reports/<YYYY-MM-DD>/<HH-MM-SS>/raw/<HH-MM-SS>_trendtide_v3_opportunities.html
reports/<YYYY-MM-DD>/<HH-MM-SS>/raw/dashboard.html
reports/<YYYY-MM-DD>/<HH-MM-SS>/ai/analysis_report.md
reports/<YYYY-MM-DD>/<HH-MM-SS>/ai/analysis_report.json
```

推荐优先查看 `.xlsx` 或 `.html`。

## 10. V3 新增功能使用指南

### 10.1 历史结果存档去重

默认开启：

```env
CHAOXUN_HISTORY_ENABLED=true
CHAOXUN_HISTORY_DB_PATH="data/trendtide.sqlite3"
```

每次运行后，机会会写入 SQLite 历史库。再次出现的关键词会自动累加 `出现次数`，并保留 `首次发现`、`最近出现`、`状态`、`备注`。

### 10.2 每日自动运行脚本

手动运行：

```powershell
.\scripts\run_daily.ps1
```

Windows 任务计划程序里可以把执行程序设为 `powershell`，参数设为：

```powershell
-ExecutionPolicy Bypass -File "C:\Users\13377\Desktop\新建文件夹\py-buniss\scripts\run_daily.ps1"
```

### 10.3 关键词黑名单

命中黑名单的关键词会直接过滤掉：

```env
CHAOXUN_BLACKLIST_KEYWORDS="lyrics,porn,torrent,crack,coupon,weather,lottery"
```

适合放不想做、风险高、低商业价值的词。

### 10.4 短期热点规则

命中短期热点词不会删除，但会降低机会分，并写入 `热点标签` 和 `热点风险分`：

```env
CHAOXUN_HOTSPOT_KEYWORDS="movie,netflix,showtime,celebrity,lawsuit,game score,nyt,exam,election"
```

适合标记影视、新闻、名人、考试、选举等短周期词。

### 10.5 结构化 AI 输出校验

默认开启 AI：

```env
CHAOXUN_AI_ENABLED=true
CHAOXUN_AI_TIMEOUT_SECONDS=20
CHAOXUN_AI_MAX_RETRIES=1
CHAOXUN_AI_BATCH_SIZE=8
CHAOXUN_AI_ANALYSIS_TOP_N=60
```

如果 AI 超时、返回非 JSON 或解析失败，系统会自动使用本地保底分析，不会中断导出。

网络慢时建议先关闭：

```env
CHAOXUN_AI_ENABLED=false
```

### 10.6 轻量 Web 看板

默认开启：

```env
CHAOXUN_DASHBOARD_ENABLED=true
```

每次运行后会生成：

```text
reports/<YYYY-MM-DD>/<HH-MM-SS>/raw/dashboard.html
```

用浏览器打开即可查看机会分、关键词、需求解释、风险、状态和链接。

### 10.7 Notion / 飞书 / Webhook 推送

配置 Webhook 地址：

```env
CHAOXUN_NOTIFY_WEBHOOK_URL="https://your-webhook-url"
CHAOXUN_NOTIFY_MIN_PRIORITY="高"
```

系统会把高优先级机会推送出去。飞书机器人、Notion 自动化、企业微信或自建服务都可以，只要接收 JSON POST。

### 10.8 Product Hunt / GitHub Trending 信号

开启外部验证层后自动启用：

```env
CHAOXUN_V2_ENABLED=true
CHAOXUN_V2_MAX_KEYWORDS=12
```

系统会对前 12 个高分关键词补充 HN、Product Hunt、GitHub Trending 和 Sitemap 信号。

### 10.9 趋势区域

默认只跑 `core`，也就是 `GB + US`：

```env
CHAOXUN_TREND_REGION=core
CHAOXUN_TREND_GEOS="GB,US"
```

输出里的 `主要国家` 会显示命中的地区列表。当前默认不再做多国家大盘扫，只保留这两个核心市场。

```env
CHAOXUN_TREND_GEOS="GB,US"
```

### 10.10 历史趋势数据库

历史库默认写入：

```text
data/trendtide.sqlite3
```

它会保存每个关键词的历史快照和出现次数。这个文件是本地数据，不会提交到 Git。

### 10.11 机会状态追踪

更新某个关键词状态：

```bash
uv run python src/cli/status_cli.py "ai video generator" --status "持续观察" --notes "SERP 前10有小站，值得做工具页"
```

状态建议只用这四类：

```text
待验证
已建站
已放弃
持续观察
```

### 10.12 团队协作和任务分配

当前版本不做登录系统，而是只用历史库字段记录状态和备注：

```bash
uv run python src/cli/status_cli.py "keyword" --status "待验证" --notes "今天检查 SERP 和域名"
```

下次运行后，导出的 Excel、CSV、JSON 和 Dashboard 会继续带出状态和备注。

### 10.13 二次报告分析

默认开启：

```env
CHAOXUN_POST_ANALYSIS_ENABLED=true
CHAOXUN_POST_ANALYSIS_TOP_N=60
CHAOXUN_POST_ANALYSIS_METRICS_PATH=""
```

主流程会在导出机会清单后，自动对最新报告做二次分析，生成 `ai/analysis_report.md` 和 `ai/analysis_report.json`。

也可以单独复跑：

```bash
uv run python src/cli/analyze_report.py reports/2026-08-27/23-00-17/raw/23-00-17_trendtide_v3_opportunities.csv
```

如果你有 SEO 指标文件，可额外传入：

```bash
uv run python src/cli/analyze_report.py reports/2026-08-27/23-00-17_trendtide_v3_opportunities.csv --metrics metrics.csv
```

## 11. 推荐使用流程

1. 每天先用较小的 `CHAOXUN_SEED_LIMIT` 试跑。
2. 打开机会清单，按 `机会分` 和 `优先级` 排序。
3. 对高优先级关键词执行 `今日验证动作`。
4. 打开 Google 搜索前 10 结果，判断是否已有强竞争页面。
5. 打开 `趋势复核`，确认是否只是短期事件。
6. 打开 `域名检查`，判断是否值得抢域名或做品牌词组合。
7. 选 1-3 个词快速做站点、轻工具或内容页。

## 12. 当前限制

- Google Trends 和 Autocomplete 接口可能受到网络、地区和限流影响。
- `3 个月内新词` 在 V1 中是基于 7 天 Rising 与联想信号的近似判定，不等同于完整历史数据库判断。
- AI 分析是辅助判断，不应直接当作商业结论。
- 当前看板是本地静态 HTML，不包含登录权限和实时多人编辑。

## 13. 后续路线

### 已完成

- 增加历史结果存档去重。
- 增加每日自动运行脚本。
- 增加关键词黑名单和短期热点规则。
- 增加更稳定的结构化 AI 输出校验。
- 增加轻量 Web 看板。
- 增加 Notion / 飞书 / 邮件推送。
- 增加 Product Hunt、GitHub Trending 等产品/开发者信号。
- 增加趋势区域预设，默认只保留 `core=GB+US`。
- 增加历史趋势数据库。
- 增加机会追踪状态：待验证、已建站、已放弃、持续观察。
- 增加团队协作和任务分配。

### 后续可继续增强

- 把静态看板升级为 FastAPI / Streamlit 可编辑工作台。
- 增加真正的 Google SERP 抓取或 SerpAPI 接入。
- 增加团队账号、登录、权限和在线状态协同。
- 增加更严格的 Pydantic 结构化输出校验。
