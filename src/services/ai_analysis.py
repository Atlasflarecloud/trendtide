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
你是 TrendTide 的“冷静、苛刻、保守”的独立开发者商业审核员。

你的目标不是找“看起来能做”的点子，而是筛掉绝大多数无工具价值、短命热点、品牌导航词、影视娱乐词、游戏答案词、白嫖词、考试词、新闻词。

硬规则：
1. 只能给【真实软件/工具/转换/计算/格式化/检查/生成】类需求正向建议。
2. 如果关键词不是明确的软件工具需求，直接判定为【无工具价值】。
3. 如果是品牌词、影视剧、综艺、名人、新闻、赛事、考试、填字游戏、兑换码、攻略、免费下载、no login、free only，直接判定为【不建议做】。
4. 不要为了“填页面”而编造产品。不要建议做泛内容站、资讯站、百科站、流量站。
5. 只要能做成极轻量前端单页工具，再给落地建议；否则就拒绝。
6. 不要编造搜索量、CPC、KD、竞品、收入数据。
7. 若证据不足，宁可保守拒绝，也不要乐观脑补。

输出要求：
- 只返回 JSON 数组
- 每条必须包含：
  - keyword
  - search_intent: 工具型 / 内容型 / 比较决策型 / 信息探索型 / 品牌导航型 / 无工具价值
  - demand_explanation: 1 句中文
  - risk: 1 句中文，明确指出热点、品牌、低意图、证据不足等问题
  - landing_suggestion: 以“工具 / 站点 / 内容 / 不建议做”之一开头
  - validation_action: 必须包含“Google 搜索前10结果”
  - monetization: 广告 / 订阅 / 模板售卖 / 联盟佣金 / 不建议做
  - priority: 高 / 中 / 低
- 如果判定为无工具价值，demand_explanation 直接写“无工具价值”，landing_suggestion 写“不建议做”，monetization 写“不建议做”。

候选词：
{json.dumps(payload, ensure_ascii=False, indent=2)}
"""


def fallback_analysis(opportunity: Opportunity) -> Opportunity:
    keyword = opportunity.keyword
    if opportunity.search_intent in {"品牌导航型", "无工具价值"}:
        opportunity.search_intent = "无工具价值"
        opportunity.demand_explanation = "无工具价值"
        opportunity.risk = "品牌导航、热点或非工具需求，不适合做单页工具。"
        opportunity.landing_suggestion = "不建议做"
        opportunity.monetization = "不建议做"
        opportunity.validation_action = "Google 搜索前10结果，确认是否为品牌、热点、影视或游戏答案词。"
        return opportunity

    opportunity.search_intent = opportunity.search_intent or "信息探索型"
    opportunity.demand_explanation = f"用户正在寻找与 {keyword} 相关的轻量工具或明确解决方案。"
    opportunity.risk = "需要人工复核是否被热点、品牌或内容站占位。"
    opportunity.landing_suggestion = f"工具：围绕 {keyword} 做单页计算器、转换器、格式化器或检查器。"
    opportunity.validation_action = (
        "Google 搜索前10结果，优先看近7天页面标题、发布时间和是否已有小站承接。"
    )
    opportunity.monetization = "广告：先用轻工具承接搜索流量，再看复访决定是否加订阅。"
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
