# TrendTide V4 开发索引

## 主流程

1. 从场景化 seed words 均匀取样。
2. 请求 Google Autocomplete。
3. 请求 Google Trends Rising。
4. 按 seed、GEO 和 timeframe 使用本地 checkpoint。
5. 过滤短词、品牌导航、非工具意图和短期热点。
6. 选择来源多样化的候选池。
7. 输出 Top 5 趋势 Markdown 和最多 10 条候选的 SEO CSV。
8. 可选导入人工 SEO 数据并重新排序。

## 代码导航

- `src/trendtide/cli/run_cli.py`：命令行参数和区域选择。
- `src/trendtide/config/settings.py`：环境变量和默认配置。
- `src/trendtide/orchestration/pipeline.py`：采集、缓存、候选池和 SEO 重排。
- `src/trendtide/core/`：seed、采集、清洗、过滤和 SEO 指标。
- `src/trendtide/output/export_list.py`：Markdown 和 CSV 输出。
- `tests/`：离线单元测试。

## 明确不做

- AI、LLM、Prompt 和模型调用。
- 自动生成 Slug、Title、H1 或公式。
- Webhook、Dashboard、团队状态和历史数据库。
- 自动判断收益或替代人工 SERP 复核。

## 常用命令

```bash
uv sync
uv run trendtide
uv run trendtide --seo-metrics "reports/..._seo_metrics.csv"
uv run trendtide --region nz
uv run trendtide --geos CA,AU,NZ,GB,US
uv run ruff format .
uv run ruff check src tests scripts
uv run python -m unittest discover -s tests
```
