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

观潮需求雷达 V2 的目标，是把这套高频、重复、但很有价值的调研流程自动化，并用社区与 Sitemap 信号验证新词背后的需求质量。

## 2. 产品定位

观潮是面向出海独立站、AI 工具创业者和独立开发者的「新词机会自动化挖掘工具」。

V2 解决两个核心问题：

> 每天自动发现 Google 上正在飙升、可能还没有被充分满足的新需求关键词，并输出可直接用于建站、做工具或写内容的机会清单。

> 对高分关键词补充 Reddit / HN / Sitemap 外部证据，判断它是短期热词、真实痛点，还是值得继续抢先做站的蓝海机会。

## 3. 核心原则

- 只做新词机会，不做老词竞争分析。
- 只保留高 ROI 免费数据源：Google Autocomplete 和 Google Trends。
- V2 增强层只使用免费公开信号：Reddit 搜索、HN Algolia、公开 Sitemap。
- 时间范围固定为最近 7 天，优先关注 Rising 飙升词。
- 以内置词根库驱动扫描，减少人工输入。
- AI 只做需求解释和判断辅助，不编造搜索量、收入、竞品数据。
- 输出必须能直接支持下一步动作：查域名、看搜索结果、做页面或工具。

## 4. V2 功能范围

### 4.1 内置词根库

系统内置出海常用词根种子库，用于驱动每天的关键词扫描。

对应文件：

```text
src/seed_words.py
```

### 4.2 Google 下拉联想采集

系统会基于词根自动执行三类扩词方式：

- 词根后空格，例如 `ai `
- 词根前空格，例如 ` ai`
- 多词词根中间空格变体，例如 `product  photo`

对应文件：

```text
src/auto_complete.py
```

### 4.3 Google Trends 7 天 Rising 抓取

系统会将词根和联想词送入 Google Trends，并固定读取最近 7 天的 Rising 飙升词。

对应文件：

```text
src/trend_crawl.py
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
src/filter_v1.py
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
src/ai_analysis.py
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
src/export_list.py
```

### 4.7 V2 外部信号验证

系统会对高分机会词追加轻量验证：

- Reddit 最近讨论信号
- Hacker News 最近文章信号
- 配置的大站 Sitemap 新增 URL 信号

对应文件：

```text
src/v2_signals.py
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
| 社区信号分 | Reddit / HN 命中证据的加权分 |
| 社区证据 | 外部讨论标题、链接、来源和分数 |
| Sitemap信号分 | 配置 Sitemap 中命中 URL 的加权分 |
| Sitemap证据 | 命中的 Sitemap URL 与 lastmod |
| V2综合分 | V1 机会分 + V2 验证分后的综合分 |
| V2验证摘要 | 外部验证信号摘要 |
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
| requests | 采集 Google 联想、社区 API 和 Sitemap |

### 6.3 外部数据源

- Google Autocomplete 公共联想接口
- Google Trends 7 天 Rising 数据
- Reddit 搜索公开 JSON
- Hacker News Algolia Search API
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
    seed_words.py
    auto_complete.py
    trend_crawl.py
    filter_v1.py
    v2_signals.py
    ai_analysis.py
    export_list.py
    config/
      settings.py
```

旧版 Reddit RSS 简报模块仍保留在 `src/reddit/`、`src/ai/`、`src/archive/` 中，但 V2 主流程使用新的 `src/v2_signals.py` 验证层。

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

CHAOXUN_SEED_LIMIT=8
CHAOXUN_AUTOCOMPLETE_LIMIT=10
CHAOXUN_AUTOCOMPLETE_TIMEOUT_SECONDS=4
CHAOXUN_AUTOCOMPLETE_RETRIES=2
CHAOXUN_TREND_GEO=US
CHAOXUN_TREND_TIMEFRAME="now 7-d"
CHAOXUN_TREND_SLEEP_SECONDS=1.5
CHAOXUN_MIN_RISING_VALUE=1

CHAOXUN_V2_ENABLED=false
CHAOXUN_V2_MAX_KEYWORDS=12
CHAOXUN_V2_REQUEST_TIMEOUT_SECONDS=8
CHAOXUN_V2_COMMUNITY_LIMIT=5
CHAOXUN_V2_REDDIT_SUBREDDITS="SideProject,MicroSaaS,SaaS,indiehackers,EntrepreneurRideAlong"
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
| CHAOXUN_SEED_LIMIT | 单次扫描词根数量，试跑建议先设小 |
| CHAOXUN_AUTOCOMPLETE_LIMIT | 每批词根联想词上限 |
| CHAOXUN_AUTOCOMPLETE_TIMEOUT_SECONDS | Google 联想接口单次连接和读取超时秒数 |
| CHAOXUN_AUTOCOMPLETE_RETRIES | Google 联想接口失败重试次数 |
| CHAOXUN_TREND_GEO | Trends 查询地区，默认 US |
| CHAOXUN_TREND_TIMEFRAME | Trends 时间范围，默认最近 7 天 |
| CHAOXUN_TREND_SLEEP_SECONDS | Trends 请求间隔，降低限流风险 |
| CHAOXUN_MIN_RISING_VALUE | Rising 最小保留阈值 |
| CHAOXUN_V2_ENABLED | 是否启用 V2 外部验证层 |
| CHAOXUN_V2_MAX_KEYWORDS | V2 只验证前多少个高分关键词 |
| CHAOXUN_V2_REQUEST_TIMEOUT_SECONDS | V2 外部请求超时 |
| CHAOXUN_V2_COMMUNITY_LIMIT | 每个关键词保留的社区证据数 |
| CHAOXUN_V2_REDDIT_SUBREDDITS | Reddit 搜索限定社区列表 |
| CHAOXUN_V2_SITEMAP_LIMIT | 每个关键词保留的 Sitemap 证据数 |
| CHAOXUN_V2_SITEMAP_URLS | 逗号分隔的 Sitemap URL 列表 |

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
reports/<YYYY-MM-DD>/<HH-MM-SS>_trendtide_v2_opportunities.xlsx
reports/<YYYY-MM-DD>/<HH-MM-SS>_trendtide_v2_opportunities.csv
reports/<YYYY-MM-DD>/<HH-MM-SS>_trendtide_v2_opportunities.json
reports/<YYYY-MM-DD>/<HH-MM-SS>_trendtide_v2_opportunities.html
```

推荐优先查看 `.xlsx` 或 `.html`。

## 10. 推荐使用流程

1. 每天先用较小的 `CHAOXUN_SEED_LIMIT` 试跑。
2. 打开机会清单，按 `机会分` 和 `优先级` 排序。
3. 对高优先级关键词执行 `今日验证动作`。
4. 打开 Google 搜索前 10 结果，判断是否已有强竞争页面。
5. 打开 `趋势复核`，确认是否只是短期事件。
6. 打开 `域名检查`，判断是否值得抢域名或做品牌词组合。
7. 选 1-3 个词快速做站点、轻工具或内容页。

## 11. 当前限制

- Google Trends 和 Autocomplete 接口可能受到网络、地区和限流影响。
- `3 个月内新词` 在 V1 中是基于 7 天 Rising 与联想信号的近似判定，不等同于完整历史数据库判断。
- AI 分析是辅助判断，不应直接当作商业结论。
- 当前看板是本地静态 HTML，不包含登录权限和实时多人编辑。

## 12. 后续路线

### 已完成

- 增加历史结果存档去重。
- 增加每日自动运行脚本。
- 增加关键词黑名单和短期热点规则。
- 增加更稳定的结构化 AI 输出校验。
- 增加轻量 Web 看板。
- 增加 Notion / 飞书 / 邮件推送。
- 增加 Product Hunt、GitHub Trending 等产品/开发者信号。
- 增加多地区趋势比较。
- 增加历史趋势数据库。
- 增加机会追踪状态：待验证、已建站、已放弃、持续观察。
- 增加团队协作和任务分配。

### 后续可继续增强

- 把静态看板升级为 FastAPI / Streamlit 可编辑工作台。
- 增加真正的 Google SERP 抓取或 SerpAPI 接入。
- 增加团队账号、登录、权限和在线状态协同。
- 增加更严格的 Pydantic 结构化输出校验。
