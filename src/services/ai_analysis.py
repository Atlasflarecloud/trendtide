"""LLM delivery-pack generation for TrendTide V4."""

from __future__ import annotations

import json
import re

from config.settings import AI_ANALYSIS_TOP_N, AI_MODEL, AI_PROGRESS_ENABLED, AI_TIMEOUT_SECONDS
from core.filter_v1 import Opportunity


def slugify(keyword: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", keyword.lower()).strip("-")
    return f"/{slug or 'tool'}"


def build_analysis_prompt(opportunities: list[Opportunity]) -> str:
    payload = [
        {
            "keyword": item.keyword,
            "heat_growth": item.heat_growth,
            "countries": item.main_countries,
            "score": item.opportunity_score,
            "source_query": item.source_query,
        }
        for item in opportunities
    ]

    return f"""
你是 TrendTide V4 的独立建站交付助手。

任务：把候选工具词转成可直接用于 Next.js 单页工具站的交付包。

硬规则：
1. 只输出 JSON 数组，不要 Markdown 代码块，不要解释。
2. 不写宏观市场分析，不写竞品推测，不编造搜索量、CPC、收入。
3. 每个 keyword 必须输出一个极轻量工具站方案，核心逻辑要能复制给 React/Next.js 开发。
4. 如果公式不确定，用清晰的自然语言伪代码描述输入、处理步骤、输出，不要假装有权威公式。
5. Suggested Slug 必须是小写英文路径，以 / 开头，单词用 - 连接。
6. SEO Meta 只需要 title 和 h1，避免标题党。

每条 JSON 必须包含：
- keyword
- suggested_slug
- seo_title
- seo_h1
- core_logic

候选词：
{json.dumps(payload, ensure_ascii=False, indent=2)}
""".strip()


def parse_json_response(content: str) -> list[dict]:
    text = content.strip()
    if text.startswith("```json"):
        text = text.removeprefix("```json").strip()
    if text.startswith("```"):
        text = text.removeprefix("```").strip()
    if text.endswith("```"):
        text = text.removesuffix("```").strip()
    parsed = json.loads(text)
    return parsed if isinstance(parsed, list) else []


def fallback_delivery_pack(opportunity: Opportunity) -> Opportunity:
    title_keyword = opportunity.keyword.title()
    opportunity.suggested_slug = slugify(opportunity.keyword)
    opportunity.seo_title = f"{title_keyword} Online"
    opportunity.seo_h1 = title_keyword
    opportunity.core_logic = (
        "Inputs: collect the values implied by the keyword. "
        "Process: validate required fields, normalize units, run the simple calculation or "
        "conversion, then format the result with a short explanation. "
        "Output: primary result, assumptions, and reset/copy actions."
    )
    return opportunity


def apply_delivery_pack(opportunity: Opportunity, item: dict) -> Opportunity:
    opportunity.suggested_slug = str(
        item.get("suggested_slug") or item.get("Suggested Slug") or slugify(opportunity.keyword)
    ).strip()
    if not opportunity.suggested_slug.startswith("/"):
        opportunity.suggested_slug = f"/{opportunity.suggested_slug.lstrip('/')}"
    opportunity.seo_title = str(item.get("seo_title") or item.get("SEO Title") or "").strip()
    opportunity.seo_h1 = str(item.get("seo_h1") or item.get("H1") or "").strip()
    opportunity.core_logic = str(
        item.get("core_logic") or item.get("Core Logic / Formula") or ""
    ).strip()

    if not opportunity.seo_title or not opportunity.seo_h1 or not opportunity.core_logic:
        return fallback_delivery_pack(opportunity)
    return opportunity


def analyze_opportunities(client, opportunities: list[Opportunity]) -> list[Opportunity]:
    if not opportunities:
        return []

    targets = sorted(opportunities, key=lambda item: (-item.opportunity_score, item.keyword))[
        :AI_ANALYSIS_TOP_N
    ]
    if AI_PROGRESS_ENABLED:
        print(f"AI 建站交付包生成: {len(targets)} 条")

    if client is None or not getattr(client, "api_key", None):
        return [fallback_delivery_pack(item) for item in targets]

    try:
        response = client.chat.completions.create(
            model=AI_MODEL,
            messages=[{"role": "user", "content": build_analysis_prompt(targets)}],
            temperature=0.1,
            timeout=AI_TIMEOUT_SECONDS,
        )
        parsed = parse_json_response(response.choices[0].message.content or "[]")
    except Exception as exc:
        print(f"AI 交付包生成失败，使用本地保底: {type(exc).__name__}: {exc}")
        return [fallback_delivery_pack(item) for item in targets]

    by_keyword = {
        str(item.get("keyword", "")).lower(): item for item in parsed if isinstance(item, dict)
    }
    return [
        apply_delivery_pack(opportunity, by_keyword.get(opportunity.keyword.lower(), {}))
        for opportunity in targets
    ]
