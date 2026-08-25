# 观潮 TrendTide 需求雷达 V1

英文名：`TrendTide`  
项目代码：`CHAOXUN-V1` / `潮寻 V1`

观潮是面向出海独立站与 AI 工具创业者的「新词机会自动化挖掘工具」。V1 严格聚焦最小可跑流程：内置词根库、Google 下拉联想扩词、Google Trends 7 天 Rising 飙升词、AI 需求解析、过滤排序、输出机会清单。

## V1 范围

- 只做 3 个月内飙升的新词机会，不做老词竞争分析。
- 数据源只使用 Google Autocomplete 和 Google Trends 7 天 Rising。
- 内置 shipsolo 词根种子库，默认每日可轮询扫描。
- AI 输出需求场景、短期热点风险、搜索意图、落地产品形态、变现方式、优先级。
- 输出 `xlsx`、`csv`、`json` 和 `html` 机会清单。

V1 刻意不做 Reddit、HN、Sitemap、Ahrefs、用户系统和登录后台。

## 目录

```text
src/
  main.py           # 一键运行入口
  seed_words.py     # 词根库
  auto_complete.py  # Google 联想挖词
  trend_crawl.py    # Google Trends 7 天 Rising
  ai_analysis.py    # AI 需求解析
  filter_v1.py      # 新词过滤规则
  export_list.py    # 机会清单导出
```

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

CHAOXUN_SEED_LIMIT=8
CHAOXUN_AUTOCOMPLETE_LIMIT=10
CHAOXUN_AUTOCOMPLETE_TIMEOUT_SECONDS=4
CHAOXUN_AUTOCOMPLETE_RETRIES=2
CHAOXUN_TREND_GEO=US
```

`CHAOXUN_SEED_LIMIT` 建议先用小数字试跑，确认网络与接口稳定后再放大。

如果 AI 接口响应慢，可以临时关闭 AI，系统会使用本地保底分析并继续导出：

```env
CHAOXUN_AI_ENABLED=false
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
reports/<YYYY-MM-DD>/<HH-MM-SS>_chaoxun_v1_opportunities.*
```

## 输出字段

关键词｜热度涨幅｜主要国家｜新词判定｜来源词根｜机会分｜搜索意图｜需求解释｜风险｜落地建议｜今日验证动作｜变现方式｜域名检查｜趋势复核｜优先级

## 文章方法论对应

- 《怎样用 Google 挖掘新词需求》：落实为 122 词根、Autocomplete 三种扫描、Trends 7 天 Rising、新词机会清单。
- 《AI 出海需求挖掘方法》：落实为 AI 解释需求、国家/事件风险、可落地形态和优先级，不把搜索信号直接当商业结论。
- 《独立开发者出海指南》：落实为站点 / 工具 / 内容三类最小产品形态，并补充变现方式和域名检查入口。
- 《离开大厂第一个月》：落实为“今日验证动作”，把机会清单变成每天可执行的调研与建站节奏。
