# 观潮 TrendTide 机会工作台

英文名：`TrendTide`  
项目代码：`CHAOXUN-V3` / `潮寻 V3`

观潮是面向出海独立站与 AI 工具创业者的「新词机会工作台」。当前版本已经覆盖 Google 新词挖掘、社区/站点信号验证、历史数据库、状态追踪、静态看板、Webhook 推送，以及“先爬取、后分析”的二次报告解读。

## 当前能力

- 只做 3 个月内飙升的新词机会，不做老词竞争分析。
- 数据源只使用 Google Autocomplete 和 Google Trends 7 天 Rising。
- 默认趋势区域是 `core`，只跑 `GB + US`，避免一上来扫太多国家。
- 可选增强 HN / Product Hunt / GitHub Trending / Sitemap 外部验证信号。
- 内置高纯度工具型词根种子库，默认只保留 calculator / converter / formatter / generator / checker / validator / extractor / humanizer。
- AI 输出需求场景、短期热点风险、搜索意图、落地产品形态、变现方式、优先级。
- 主流程默认只让 AI 详细分析前 60 条高分机会，其余走本地保底。
- 输出 `xlsx`、`csv`、`json` 和 `html` 机会清单。
- 自动对导出的机会清单做二次分析，生成 `analysis_report.md` 和 `analysis_report.json`。

当前版本仍刻意不做 Ahrefs、用户系统、登录后台和在线多人看板。

## 工程化

- `ruff` 负责代码格式化和静态检查，相当于 Python 里的 `prettier + eslint`。
- `scripts/commitlint.py` 负责提交信息校验，默认按 Conventional Commits 规则。
- `.lefthook.yml` 已经配好，装上 Lefthook 后可以直接接管本地 hooks。

常用命令：

```bash
uv sync
uv run ruff format .
uv run ruff check .
uv run python scripts/commitlint.py .git/COMMIT_EDITMSG
lefthook install
```

## 目录

```text
src/
  main.py           # 一键运行入口
  core/             # 词根、联想、趋势、过滤、规则
  services/         # AI、外部验证、报告分析、通知
  output/           # 导出、看板、产物命名
  storage/           # 历史库
  cli/              # 命令行入口
  orchestration/    # 流程编排
  config/           # 配置
```

`main.py` 只负责启动，`pipeline.py` 负责串联全流程，`artifacts.py` 负责统一报告和输出文件路径。

## 配置

复制或编辑 `.env`：

```env
AI_API_KEY="your-key"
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
CHAOXUN_TRENDS_ENABLED=true
CHAOXUN_TREND_429_COOLDOWN_SECONDS=60
CHAOXUN_TREND_REQUEST_RETRIES=2
CHAOXUN_TREND_REQUEST_BACKOFF_FACTOR=0.5

CHAOXUN_BLACKLIST_KEYWORDS="lyrics,song,music video,movie,film,tv series,episode,recap,spoiler,ending explained,cast,trailer,roblox,wordle,answer key,answers,cheat code,redeem code,gift code,promo code,coupon,torrent,crack,pirated,porn,nsfw,weather,lottery"
CHAOXUN_HOTSPOT_KEYWORDS="breaking news,viral,celebrity,actor,actress,movie,series,tv,netflix,game score,world cup,election,lawsuit,court,exam,results,trending,controversy,leak"

CHAOXUN_HISTORY_ENABLED=true
CHAOXUN_DASHBOARD_ENABLED=true
CHAOXUN_NOTIFY_WEBHOOK_URL=""

CHAOXUN_V2_ENABLED=false
CHAOXUN_V2_MAX_KEYWORDS=12
CHAOXUN_V2_SITEMAP_URLS=""

CHAOXUN_POST_ANALYSIS_ENABLED=true
CHAOXUN_POST_ANALYSIS_TOP_N=60
CHAOXUN_POST_ANALYSIS_METRICS_PATH=""
```

`CHAOXUN_SEED_LIMIT` 建议先用小数字试跑，确认网络与接口稳定后再放大。

如果 AI 接口响应慢，可以临时关闭 AI，系统会使用本地保底分析并继续导出：

```env
CHAOXUN_AI_ENABLED=false
```

如果你这台机器上的 Google Trends 老是初始化失败，直接关掉 Trends：

```env
CHAOXUN_TRENDS_ENABLED=false
```

如果你只想跑英美趋势，保持默认即可；也可以手动指定：

```bash
uv run python src/main.py --region core
uv run python src/main.py --region north_america
uv run python src/main.py --geos GB,US
```

## 运行

```bash
uv sync --no-install-project
uv run python src/main.py
```

或直接运行：

```bash
python src/main.py
```

输出会生成在：

```text
reports/<YYYY-MM-DD>/<HH-MM-SS>/raw/<HH-MM-SS>_trendtide_v3_opportunities.*
reports/<YYYY-MM-DD>/<HH-MM-SS>/raw/dashboard.html
reports/<YYYY-MM-DD>/<HH-MM-SS>/ai/analysis_report.md
reports/<YYYY-MM-DD>/<HH-MM-SS>/ai/analysis_report.json
```

如果你想对某个历史报告单独复跑二次分析：

```bash
uv run python src/cli/analyze_report.py reports/2026-08-27/23-00-17/raw/23-00-17_trendtide_v3_opportunities.csv
```

## 输出字段

关键词｜热度涨幅｜主要国家｜新词判定｜来源词根｜机会分｜搜索意图｜需求解释｜风险｜落地建议｜今日验证动作｜变现方式｜域名检查｜趋势复核｜社区信号分｜社区证据｜Sitemap信号分｜Sitemap证据｜首次发现｜最近出现｜出现次数｜状态｜备注｜热点标签｜热点风险分｜清洗标签｜清洗风险分｜优先级｜趋势区域

## 已完成路线图

- 历史结果存档去重：本地 SQLite 记录首次发现、最近出现、出现次数、状态和备注。
- 每日运行脚本：`scripts/run_daily.ps1`。
- 黑名单和短期热点规则：通过 `.env` 配置过滤或降权。
- 结构化 AI 输出校验：AI 失败或 JSON 无效时自动走本地保底分析。
- 轻量 Web 看板：每次导出生成 `dashboard.html`。
- Notion / 飞书 / 通用 Webhook：配置 `CHAOXUN_NOTIFY_WEBHOOK_URL` 后推送高优先级机会。
- Product Hunt、GitHub Trending：作为外部开发者/产品信号。
- 趋势区域切换：默认 `core` 只跑 `GB + US`，也可用 `CHAOXUN_TREND_REGION` 或 `CHAOXUN_TREND_GEOS` 切换。
- 机会追踪状态：导出字段包含 `状态 / 备注`，历史库会持续保留。

## 更新机会状态

```bash
uv run python src/cli/status_cli.py "ai video generator" --status "持续观察" --notes "SERP 前10有小站，值得做工具页"
```

## 文章方法论对应

- 《怎样用 Google 挖掘新词需求》：落实为高纯度工具型词根、Autocomplete、Trends 7 天 Rising、新词机会清单。
- 《AI 出海需求挖掘方法》：落实为 AI 解释需求、国家/事件风险、可落地形态和优先级，不把搜索信号直接当商业结论。
- 《独立开发者出海指南》：落实为站点 / 工具 / 内容三类最小产品形态，并补充变现方式和域名检查入口。
- 《离开大厂第一个月》：落实为“今日验证动作”，把机会清单变成每天可执行的调研与建站节奏。
