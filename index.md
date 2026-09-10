# TrendTide V4 开发索引

项目代码：`CHAOXUN-V4`
定位：个人极简长尾工具词挖掘器

## 主流程

1. 从场景化复合工具词根均匀取样。
2. 执行 Google Autocomplete 三种查询变体。
3. 查询 Google Trends 最近 7 天 Rising；`core` 覆盖 CA、AU、NZ、GB、US。
4. 按 seed、GEO 和 timeframe 复用本地 checkpoint。
5. 过滤不足三词、品牌导航、非工具意图和边界匹配的黑名单词。
6. 对短期热点降权，按趋势涨幅与工具意图排序。
7. 仅将 Top 10 送入 AI；AI 不可用时使用类型化本地交付模板。
8. 输出 Top 5 单个 Markdown，包含 Slug、Title、H1、核心公式/算法和复核链接。

## 代码导航

- `src/trendtide/cli/run_cli.py`：CLI 与区域选择。
- `src/trendtide/config/settings.py`：环境配置与区域预设。
- `src/trendtide/orchestration/pipeline.py`：主流程与 checkpoint。
- `src/trendtide/core/`：词根、采集、筛选、清洗与评分。
- `src/trendtide/services/ai_analysis.py`：AI/本地建站交付包。
- `src/trendtide/output/export_list.py`：单文件 Markdown 输出。
- `tests/`：离线单元与回归测试。

## 常用命令

```bash
uv sync
uv run trendtide
uv run trendtide --region nz
uv run trendtide --geos CA,AU,NZ,GB,US
uv run ruff format .
uv run ruff check src tests scripts
uv run python -m unittest discover -s tests
```

## 明确不做

Webhook、团队状态、历史 SQLite 工作台、Dashboard、HN / Product Hunt / GitHub Trending / Sitemap 外部验证、多格式重复导出和报告后二次分析均不属于 V4 主流程。
