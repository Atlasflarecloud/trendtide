# TrendTide V4 项目说明

## 1. 定位

TrendTide V4 是一个个人使用的纯 Python 长尾工具词发现器。

目标不是生成完整的建站方案，而是在一次运行后给出一小批值得人工复核的关键词：

```text
Seed Words
  -> Google Autocomplete
  -> Google Trends Rising
  -> 本地缓存
  -> 规则过滤
  -> 来源多样化候选池
  -> Top 5 趋势报告
```

## 2. 边界

### 保留

- 场景化 seed words。
- Google Autocomplete 扩展。
- Google Trends Rising。
- GEO、timeframe 和 seed 级别的本地 checkpoint。
- 工具意图、品牌、黑名单和热点过滤。
- 来源多样化候选池。
- Markdown 报告。
- 可选的人工 SEO CSV。

### 删除

- AI、LLM、Prompt、OpenAI 和模型配置。
- 自动生成建站三件套。
- 自动猜测公式、伪代码或专业领域逻辑。
- Webhook、Dashboard、团队协作、历史数据库和多格式导出。

脚本只提供信号，不替代人工判断。

## 3. 输出

运行：

```bash
uv run trendtide
```

生成：

```text
reports/<YYYY-MM-DD>/<HH-MM-SS>/<HH-MM-SS>_trendtide_v4_top_tools.md
reports/<YYYY-MM-DD>/<HH-MM-SS>/<HH-MM-SS>_trendtide_v4_top_tools_seo_metrics.csv
```

报告字段：

- Keyword
- Trend Score
- Rising
- GEO
- 来源词
- 搜索意图
- 风险
- Google Trends 链接
- 域名检查链接
- 人工复核清单

报告不会输出：

- Slug
- SEO Title
- H1
- Core Logic / Formula
- AI 生成内容

## 4. 人工 SEO 数据

CSV 是可选输入，最多保留 10 个候选：

```text
keyword,intitle_count,monthly_volume,kd,backlink_cost_usd,click_value_usd
```

填写后重新运行：

```bash
uv run trendtide --seo-metrics "reports/..._seo_metrics.csv"
```

KGR、EKGR、KDROI 和外链成本估算仅用于辅助比较，不代表真实搜索量、排名难度或收益。

## 5. 配置

核心配置位于 `src/trendtide/config/settings.py`。

```env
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

## 6. 候选筛选

默认要求：

```text
len(keyword.split()) >= 3
```

保留包含工具意图的词，例如：

```text
calculator
converter
tracker
tool
chart
formula
generator
checker
validator
solver
```

过滤：

- 品牌导航。
- 娱乐、影视、新闻和游戏答案。
- 兑换码、盗版、彩票、天气等低价值词。
- 明显的下载、本地服务和短期热点意图。

热点词会被降权或标记风险，而不是伪装成稳定机会。

## 7. 目录

```text
trendtide/
  README.md
  PROJECT.md
  pyproject.toml
  uv.lock
  scripts/
  src/
    main.py
    trendtide/
      cli/
      config/
      core/
      orchestration/
      output/
  tests/
```

## 8. 限制

- Google Autocomplete 和 Google Trends 可能受网络、地区和限流影响。
- Rising 值是趋势信号，不等于真实搜索量。
- 本地缓存不是长期趋势数据库。
- SEO 指标需要人工从外部工具收集。
- 医学、金融、法规和地区价格类词必须人工核验来源、版本、单位和免责声明。

## 9. 推荐用法

1. 运行脚本并打开当天 Markdown。
2. 只挑一个最像真实工具需求的词。
3. 人工查看 SERP、域名和资料来源。
4. 确认能做、值得做、能维护，再开始页面开发。
5. 做完一个页面就停，不把脚本重新扩展成工作台。
