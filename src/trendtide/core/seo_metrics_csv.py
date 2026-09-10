"""CSV import and template export for manually collected SEO metrics."""

from __future__ import annotations

import csv
from pathlib import Path

from trendtide.core.seo_metrics import KeywordSeoMetrics

CSV_FIELDS = [
    "keyword",
    "intitle_count",
    "monthly_volume",
    "kd",
    "backlink_cost_usd",
    "click_value_usd",
]


class SeoMetricsCsvError(ValueError):
    """Raised when a metrics CSV cannot be validated."""


def normalize_keyword(value: str) -> str:
    return " ".join(value.strip().lower().split())


def _parse_int(value: str, *, field: str, line: int, minimum: int) -> int | None:
    text = value.strip()
    if not text:
        return None
    try:
        parsed = int(text)
    except ValueError as exc:
        raise SeoMetricsCsvError(f"第 {line} 行 {field} 必须是整数，实际为 {text!r}") from exc
    if parsed < minimum:
        raise SeoMetricsCsvError(f"第 {line} 行 {field} 不能小于 {minimum}")
    return parsed


def _parse_float(
    value: str,
    *,
    field: str,
    line: int,
    minimum: float,
    maximum: float | None = None,
    inclusive_minimum: bool = True,
) -> float | None:
    text = value.strip()
    if not text:
        return None
    try:
        parsed = float(text)
    except ValueError as exc:
        raise SeoMetricsCsvError(f"第 {line} 行 {field} 必须是数字，实际为 {text!r}") from exc
    below_minimum = parsed < minimum if inclusive_minimum else parsed <= minimum
    if below_minimum:
        comparator = "不能小于" if inclusive_minimum else "必须大于"
        raise SeoMetricsCsvError(f"第 {line} 行 {field} {comparator} {minimum:g}")
    if maximum is not None and parsed > maximum:
        raise SeoMetricsCsvError(f"第 {line} 行 {field} 不能大于 {maximum:g}")
    return parsed


def load_seo_metrics_csv(path: str | Path) -> dict[str, KeywordSeoMetrics]:
    csv_path = Path(path)
    if not csv_path.is_file():
        raise SeoMetricsCsvError(f"文件不存在: {csv_path}")

    with csv_path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise SeoMetricsCsvError("CSV 缺少表头")
        missing_headers = [field for field in CSV_FIELDS if field not in reader.fieldnames]
        if missing_headers:
            raise SeoMetricsCsvError(f"CSV 缺少字段: {', '.join(missing_headers)}")

        metrics: dict[str, KeywordSeoMetrics] = {}
        for line, row in enumerate(reader, start=2):
            keyword = normalize_keyword(row.get("keyword", ""))
            if not keyword:
                raise SeoMetricsCsvError(f"第 {line} 行 keyword 不能为空")
            if keyword in metrics:
                raise SeoMetricsCsvError(f"第 {line} 行 keyword 重复: {keyword}")

            intitle_count = _parse_int(
                row.get("intitle_count", ""),
                field="intitle_count",
                line=line,
                minimum=0,
            )
            monthly_volume = _parse_int(
                row.get("monthly_volume", ""),
                field="monthly_volume",
                line=line,
                minimum=1,
            )
            kd = _parse_float(row.get("kd", ""), field="kd", line=line, minimum=0, maximum=100)
            backlink_cost = _parse_float(
                row.get("backlink_cost_usd", ""),
                field="backlink_cost_usd",
                line=line,
                minimum=0,
                inclusive_minimum=False,
            )
            click_value = _parse_float(
                row.get("click_value_usd", ""),
                field="click_value_usd",
                line=line,
                minimum=0,
                inclusive_minimum=False,
            )
            metrics[keyword] = KeywordSeoMetrics(
                keyword=keyword,
                intitle_count=intitle_count,
                monthly_volume=monthly_volume,
                kd=kd,
                backlink_cost_usd=backlink_cost,
                click_value_usd=click_value if click_value is not None else 0.1,
            )

    return metrics


def write_seo_metrics_template(
    path: str | Path,
    keywords: list[str],
    metrics_by_keyword: dict[str, KeywordSeoMetrics] | None = None,
) -> Path:
    csv_path = Path(path)
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    available = metrics_by_keyword or {}

    with csv_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=CSV_FIELDS)
        writer.writeheader()
        for keyword in keywords:
            normalized = normalize_keyword(keyword)
            metric = available.get(normalized)
            writer.writerow(
                {
                    "keyword": keyword,
                    "intitle_count": ""
                    if metric is None or metric.intitle_count is None
                    else metric.intitle_count,
                    "monthly_volume": ""
                    if metric is None or metric.monthly_volume is None
                    else metric.monthly_volume,
                    "kd": "" if metric is None or metric.kd is None else metric.kd,
                    "backlink_cost_usd": ""
                    if metric is None or metric.backlink_cost_usd is None
                    else metric.backlink_cost_usd,
                    "click_value_usd": 0.1 if metric is None else metric.click_value_usd,
                }
            )

    return csv_path
