import re


PAIN_KEYWORDS = {
    "high_pain": ["hate", "sucks", "frustrated", "nightmare", "waste of time", "terrible", "awful", "drain"],
    "alternative": ["alternative to", "switched from", "competitor", "replacement", "instead of"],
    "tool_seeking": ["is there a tool", "software for", "looking for an app", "how do you guys manage", "any recommendations"],
    "cost_pain": ["expensive", "overpriced", "price hike", "subscription", "paying for", "cost too much"],
}

KEYWORD_WEIGHTS = {
    "high_pain": 3,
    "cost_pain": 2,
    "alternative": 2,
    "tool_seeking": 2,
}


def clean_html_content(raw_html: str) -> str:
    """清洗 Reddit RSS 中的 HTML 标签与多余空格。"""
    if not raw_html:
        return ""

    clean_text = re.sub(r"<[^>]+>", " ", raw_html)
    clean_text = re.sub(r"submitted by\s+/u/\S+\s+to\s+r/\S+", "", clean_text, flags=re.IGNORECASE)
    clean_text = re.sub(r"\s+", " ", clean_text).strip()
    return clean_text


def calculate_pain_score(text: str) -> int:
    """根据关键词命中情况计算痛点分值，用于排序。"""
    return analyze_pain_signals(text)["pain_score"]


def analyze_pain_signals(text: str) -> dict:
    """返回可解释的痛点信号，避免只有一个黑盒分数。"""
    score = 0
    matched_signals = []
    text_lower = text.lower()

    for category, keywords in PAIN_KEYWORDS.items():
        matched_keywords = [kw for kw in keywords if kw in text_lower]
        if not matched_keywords:
            continue

        weight = KEYWORD_WEIGHTS[category]
        score += weight * len(matched_keywords)
        matched_signals.append({
            "category": category,
            "weight": weight,
            "keywords": matched_keywords,
        })

    return {
        "pain_score": score,
        "matched_signals": matched_signals,
    }
