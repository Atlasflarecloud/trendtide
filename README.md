# TrendTide V4 / 观潮

项目代码：`CHAOXUN-V4`  
定位：个人极简长尾工具词挖掘器

TrendTide V4 不再是“机会工作台”，而是一把给独立开发者晚上手动运行的长尾狙击枪。

它只做一件事：

> 从高纯度复合工具词根出发，抓 Google Autocomplete 和 Google Trends CA/AU/NZ/GB/US Rising，筛掉短词和非工具型噪音，把 Top 5 关键词整理成可直接开 Next.js 工具站的交付包。

## 当前能力

- 单入口手动运行，适合每天晚上跑一次。
- 核心链路只保留 `Seed Words -> Google Autocomplete -> Google Trends (CA/AU/NZ/GB/US)`。
- `core` 默认跑加拿大、澳大利亚、新西兰、英国、美国这五个英语市场。
- 按词根、GEO 与 timeframe 写入本地 JSON 缓存；配置不匹配时自动重采，重跑时可跳过已完成词根。
- 词根下沉到自带场景的复合词，例如 pregnancy calculator、sleep calculator、cost calculator、size chart converter。
- 规则前置粗筛，只保留三词及以上的 calculator / generator / converter / tracker / tool / chart / formula 等工具意图词。
- 黑名单硬过滤娱乐八卦、影视、新闻、大选、兑换码、答案、盗版等短命热点。
- 只把粗筛后的 Top 10 送入 LLM，避免浪费 AI 算力。
- 最终只输出一个 Markdown 汇总文件，包含关键词、Slug、SEO Title、H1、核心逻辑/公式和复核链接。

已移除：Webhook 推送、团队状态 CLI、历史 SQLite 工作台、Dashboard、HN / Product Hunt / GitHub Trending / Sitemap 外部验证、多格式重复导出、二次报告分析。

## 安装

```bash
uv sync
```

核心依赖：

```text
openai
pytrends
python-dotenv
requests
```

## 配置

在项目根目录创建或编辑 `.env`：

```env
AI_API_KEY="your-key"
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
CHAOXUN_BLACKLIST_KEYWORDS="lyrics,song,music video,movie,film,cinema,tv series,episode,recap,spoiler,ending explained,cast,trailer,roblox,wordle,answer key,answers,cheat code,redeem code,gift code,promo code,coupon,torrent,crack,pirated,porn,nsfw,weather,lottery,election,president,war,breaking news"
CHAOXUN_HOTSPOT_KEYWORDS="breaking news,viral,celebrity,actor,actress,movie,series,tv,netflix,game score,world cup,election,lawsuit,court,exam,results,trending,controversy,leak"
```

不配置 `AI_API_KEY` 或设置 `CHAOXUN_AI_ENABLED=false` 时，系统会使用本地保底模板生成交付包，不会中断导出。

## 运行

```bash
uv run trendtide
```

也可以指定地区：

```bash
uv run trendtide --region core
uv run trendtide --region nz
uv run trendtide --geos CA,AU,NZ,GB,US
```

输出文件：

```text
reports/<YYYY-MM-DD>/<HH-MM-SS>/<HH-MM-SS>_trendtide_v4_top_tools.md
```

缓存文件：

```text
data/trendtide_v4_cache.json
```

## 输出字段

| 字段 | 说明 |
|---|---|
| Keyword | 机会关键词，带 Google Trends 复核链接 |
| Score | 内部机会分 |
| GEO | 命中的 Trends 地区 |
| Slug | 建议 Next.js URL 路径 |
| SEO Title | 页面 `<title>` 建议 |
| H1 | 页面唯一 H1 |
| Core Logic / Formula | 工具核心计算逻辑、公式或伪代码 |
| Links | 域名检查和趋势复核链接 |

## 目录

```text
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
```

[src/trendtide/orchestration/pipeline.py](src/trendtide/orchestration/pipeline.py) 是主流程。
[src/trendtide/services/ai_analysis.py](src/trendtide/services/ai_analysis.py) 只负责把 Top 10 工具词变成建站交付包。
[src/trendtide/output/export_list.py](src/trendtide/output/export_list.py) 只生成单个 Markdown 文件。

## 工程命令

```bash
uv run ruff format .
uv run ruff check src tests
uv run python -m unittest discover -s tests
```

## 使用节奏

1. 晚上运行一次 `uv run trendtide`。
2. 打开当天 Markdown，看 Top 5。
3. 对最像工具站的词查 SERP、查域名、确认公式。
4. 直接把 Slug、Title、H1、Core Logic 复制进 Next.js 页面。
5. 做完一个工具页就停，不扩成工作台。
