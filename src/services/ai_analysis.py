"""AI demand analysis for rising keyword opportunities."""

from __future__ import annotations

import json

from config.settings import (
    AI_ANALYSIS_TOP_N,
    AI_BATCH_SIZE,
    AI_MAX_RETRIES,
    AI_MODEL,
    AI_PROGRESS_ENABLED,
    AI_TIMEOUT_SECONDS,
)
from core.filter_v1 import Opportunity


def build_analysis_prompt(opportunities: list[Opportunity]) -> str:
    payload = [
        {
            "keyword": item.keyword,
            "heat_growth": item.heat_growth,
            "main_countries": item.main_countries,
            "new_word_judgement": item.is_new_word,
            "source_query": item.source_query,
            "source_queries": item.source_queries or [],
            "opportunity_score": item.opportunity_score,
            "search_intent": item.search_intent,
            "community_signal_score": item.community_signal_score,
            "community_evidence": item.community_evidence or [],
            "sitemap_signal_score": item.sitemap_signal_score,
            "sitemap_evidence": item.sitemap_evidence or [],
            "cleanup_flags": item.cleanup_flags or [],
            "cleanup_risk_score": item.cleanup_risk_score,
        }
        for item in opportunities
    ]

    return f"""
你是“观潮 TrendTide 需求雷达 V3”的出海机会分析员。请只基于下面 Google Trends 7 天 Rising、Google 联想词、HN / Product Hunt / GitHub Trending / Sitemap 证据做判断，不要编造搜索量、收入、竞品数据。

对每个关键词输出：
- keyword
- search_intent: 工具型 / 内容型 / 比较决策型 / 信息探索型
- demand_explanation: 用户真实需求场景，1 句中文
- risk: 是否可能是短期热点，特别注意国家集中、事件驱动、影视/新闻/名人/考试，以及社区证据不足的风险，1 句中文
- cleanup_flags: 如果有清洗标签，优先把它们视为噪声提醒
- landing_suggestion: 可落地产品形态，必须是“站点 / 工具 / 内容”之一开头
- validation_action: 今天就能做的验证动作，必须包含“Google 搜索前10结果”，如果有社区或 Sitemap 证据也要要求人工复核
- monetization: 广告 / 订阅 / 模板售卖 / 联盟佣金 / 暂不建议商业化 中选择一个并解释
- priority: 高 / 中 / 低

只返回 JSON 数组，不要 Markdown，不要额外解释。

候选词：
{json.dumps(payload, ensure_ascii=False, indent=2)}
"""


def fallback_analysis(opportunity: Opportunity) -> Opportunity:
    keyword = opportunity.keyword
    opportunity.search_intent = opportunity.search_intent or "信息探索型"
    opportunity.demand_explanation = f"用户正在搜索与 {keyword} 相关的新工具、教程或替代方案。"
    opportunity.risk = "需要人工复核是否由新闻事件、模型发布或社媒热点短期拉动。"
    opportunity.landing_suggestion = (
        f"站点 / 工具 / 内容：围绕 {keyword} 做解释页、用例页或轻量生成器。"
    )
    opportunity.validation_action = (
        "Google 搜索前10结果，优先看近7天页面标题、发布时间和是否已有小站承接。"
    )
    opportunity.monetization = "广告：先用内容页或轻工具承接搜索流量，再视留存和复访增加订阅。"
    return opportunity


def parse_json_response(content: str) -> list:
    text = content.strip()
    if text.startswith("```json"):
        text = text.removeprefix("```json").strip()
    if text.endswith("```"):
        text = text.removesuffix("```").strip()
    return json.loads(text)


def analyze_opportunities(
    client, opportunities: list[Opportunity], *, batch_size: int = AI_BATCH_SIZE
) -> list[Opportunity]:
    if not opportunities:
        return []

    sorted_opportunities = sorted(
        opportunities, key=lambda item: (-item.opportunity_score, item.keyword)
    )
    ai_targets = sorted_opportunities[:AI_ANALYSIS_TOP_N]
    fallback_targets = sorted_opportunities[AI_ANALYSIS_TOP_N:]
    analyzed: list[Opportunity] = []

    if fallback_targets:
        print(f"AI 只分析前 {len(ai_targets)} 条，其余 {len(fallback_targets)} 条走本地保底。")

    for index in range(0, len(ai_targets), batch_size):
        batch = ai_targets[index : index + batch_size]
        if AI_PROGRESS_ENABLED:
            print(f"AI 分析进度: {min(index + len(batch), len(ai_targets))}/{len(ai_targets)}")
        if client is None or not getattr(client, "api_key", None):
            analyzed.extend(fallback_analysis(item) for item in batch)
            continue

        try:
            response = client.chat.completions.create(
                model=AI_MODEL,
                messages=[{"role": "user", "content": build_analysis_prompt(batch)}],
                temperature=0.2,
                timeout=AI_TIMEOUT_SECONDS,
            )
            parsed = parse_json_response(response.choices[0].message.content or "[]")
        except Exception as exc:
            print(
                "AI 需求解析失败，使用本地保底分析: "
                f"{type(exc).__name__}: {exc} "
                f"(timeout={AI_TIMEOUT_SECONDS}s, retries={AI_MAX_RETRIES})"
            )
            analyzed.extend(fallback_analysis(item) for item in batch)
            continue

        analysis_by_keyword = {
            str(item.get("keyword", "")).lower(): item for item in parsed if isinstance(item, dict)
        }

        for opportunity in batch:
            item = analysis_by_keyword.get(opportunity.keyword.lower())
            if not item:
                analyzed.append(fallback_analysis(opportunity))
                continue

            opportunity.demand_explanation = str(item.get("demand_explanation", "")).strip()
            opportunity.risk = str(item.get("risk", "")).strip()
            opportunity.landing_suggestion = str(item.get("landing_suggestion", "")).strip()
            opportunity.validation_action = str(item.get("validation_action", "")).strip()
            opportunity.monetization = str(item.get("monetization", "")).strip()
            search_intent = str(item.get("search_intent", opportunity.search_intent)).strip()
            if search_intent in {"工具型", "内容型", "比较决策型", "信息探索型"}:
                opportunity.search_intent = search_intent
            priority = str(item.get("priority", opportunity.priority)).strip()
            opportunity.priority = (
                priority if priority in {"高", "中", "低"} else opportunity.priority
            )
            analyzed.append(opportunity)

    if fallback_targets:
        analyzed.extend(fallback_analysis(item) for item in fallback_targets)

    priority_order = {"高": 0, "中": 1, "低": 2}
    return sorted(
        analyzed, key=lambda item: (priority_order.get(item.priority, 1), -item.opportunity_score)
    )
