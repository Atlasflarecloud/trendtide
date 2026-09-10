# TrendTide V4

TrendTide 是一个纯 Python 的长尾工具词发现脚本。它只做一件事：

> 从 Google Autocomplete 和 Google Trends Rising 中筛出值得人工复核的工具词。

它不调用 AI，不生成建站方案，不猜公式，也不替你判断一个词最终是否值得做。

## 工作流

```text
Seed Words
  -> Google Autocomplete
  -> Google Trends Rising
  -> 本地 checkpoint
  -> 工具意图、品牌和热点过滤
  -> 来源多样化候选池
  -> Top 5 趋势报告
  -> 可选：人工填写 SEO CSV 后重新排序
```

每次运行生成：

```text
reports/<YYYY-MM-DD>/<HH-MM-SS>/<HH-MM-SS>_trendtide_v4_top_tools.md
reports/<YYYY-MM-DD>/<HH-MM-SS>/<HH-MM-SS>_trendtide_v4_top_tools_seo_metrics.csv
```

Markdown 报告包含：

- 关键词和 Google Trends 链接
- Trend Score、Rising 值和命中 GEO
- 来源词
- 搜索意图
- 清洗或热点风险
- 域名检查链接
- 人工复核清单

## 安装

```bash
uv sync
```

核心依赖：

```text
pytrends
python-dotenv
requests
```

## 配置

复制 `.env.example` 或在项目根目录创建 `.env`：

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

## 运行

```bash
uv run trendtide
```

指定区域：

```bash
uv run trendtide --region nz
uv run trendtide --geos CA,AU,NZ,GB,US
```

如果要加入人工 SEO 数据，可以填写报告旁边的 CSV：

- `intitle_count`
- `monthly_volume`
- `kd`
- `backlink_cost_usd`（可选）
- `click_value_usd`（可选）

然后重新运行：

```bash
uv run trendtide --seo-metrics "reports/..._seo_metrics.csv"
```

SEO 指标只是人工决策辅助，不是事实来源，也不是收益预测。

## 目录

```text
src/
  main.py
  trendtide/
    cli/run_cli.py
    config/settings.py
    core/
      auto_complete.py
      cleaning.py
      filter_v1.py
      keyword_matching.py
      rules.py
      seed_words.py
      seo_metrics.py
      seo_metrics_csv.py
      trend_crawl.py
    orchestration/pipeline.py
    output/
      artifacts.py
      export_list.py
tests/
```

## 工程命令

```bash
uv run ruff format .
uv run ruff check src tests scripts
uv run python -m unittest discover -s tests
```

## 人工复核

报告只负责把候选词摆到桌面上。真正决定是否开工前，检查：

1. 搜索结果页是否真的对应一个工具需求。
2. 是否有足够清楚、可靠的公开资料支持实现。
3. 是否能在个人可维护的范围内完成。
4. 医学、金融、法规和地区价格类词是否需要额外来源、版本和免责声明。
