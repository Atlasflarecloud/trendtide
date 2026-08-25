import feedparser

from core.scoring import analyze_pain_signals, clean_html_content


def build_post_record(entry, subreddit: str, pain_score: int, matched_signals: list) -> dict:
    return {
        "subreddit": subreddit,
        "title": entry.get("title", ""),
        "content": clean_html_content(entry.get("summary", ""))[:1000],
        "url": entry.get("link", ""),
        "published_at": entry.get("published", ""),
        "author": entry.get("author", ""),
        "pain_score": pain_score,
        "matched_signals": matched_signals,
        "evidence_source": "reddit_rss",
    }


def fetch_reddit_via_rss(subreddit: str, limit: int = 50) -> list:
    """通过 RSS 接口抓取 Reddit 帖子，并按痛点信号筛选排序。"""
    print(f"\n🔍 正在通过 RSS 管道检索 r/{subreddit} 的讨论...")

    rss_url = f"https://www.reddit.com/r/{subreddit}/new.rss?limit={limit}"
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleNews/2.0 Feedly/1.0",
    }

    feed = feedparser.parse(rss_url, request_headers=headers)

    if feed.bozo and not feed.entries:
        print(f"❌ r/{subreddit} RSS 解析失败，请检查网络或 Subreddit 名称是否正确。")
        return []

    scored_posts = []

    for entry in feed.entries:
        title = entry.get("title", "")
        clean_summary = clean_html_content(entry.get("summary", ""))
        full_text = f"{title} {clean_summary}"
        pain_signals = analyze_pain_signals(full_text)
        pain_score = pain_signals["pain_score"]

        if pain_score > 0:
            scored_posts.append(build_post_record(
                entry=entry,
                subreddit=subreddit,
                pain_score=pain_score,
                matched_signals=pain_signals["matched_signals"],
            ))

    scored_posts.sort(key=lambda item: item["pain_score"], reverse=True)

    if not scored_posts and feed.entries:
        print(f"💡 r/{subreddit} 未命中强痛点关键词，采用最新讨论做广谱分析...")
        for entry in feed.entries[:8]:
            scored_posts.append(build_post_record(
                entry=entry,
                subreddit=subreddit,
                pain_score=0,
                matched_signals=[],
            ))

    selected_posts = scored_posts[:12]
    print(f"✅ r/{subreddit} 成功筛选出 {len(selected_posts)} 条高价值痛点样本。")
    return selected_posts
