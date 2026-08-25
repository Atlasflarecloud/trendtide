from config.settings import AI_MODEL


def build_analysis_prompt(posts: list, subreddit: str) -> str:
    formatted_posts = "\n\n".join([
        (
            f"[Post {index + 1}]\n"
            f"Subreddit: r/{post.get('subreddit', subreddit)}\n"
            f"Title: {post['title']}\n"
            f"Published: {post.get('published_at') or 'unknown'}\n"
            f"Author: {post.get('author') or 'unknown'}\n"
            f"Pain score: {post['pain_score']}\n"
            f"Matched signals: {post.get('matched_signals', [])}\n"
            f"Summary: {post['content']}\n"
            f"URL: {post['url']}\n"
            "---"
        )
        for index, post in enumerate(posts)
    ])

    return f"""
你是一个谨慎的商业研究助理。请只基于下面这些 Reddit RSS 样本做分析，不要把推断写成事实。
如果证据不足，请明确写“证据不足”或“需要验证”。
不要编造竞品、价格、用户数量、市场规模、评论内容或帖子里没有出现的信息。

{formatted_posts}

请输出一份《Reddit 痛点证据简报》，结构如下：

# r/{subreddit} Reddit 痛点证据简报

## 1. 证据强度
- 样本数量：
- 强信号帖子数量：
- 主要限制：说明这是 RSS 摘要样本，不包含完整评论树和互动指标。

## 2. 可直接从帖子支持的痛点
| 痛点 | 证据帖子 | 命中信号 | 可信度 |
|---|---|---|---|

## 3. 谨慎机会假设
- 假设：
- 基于哪些帖子：
- 还缺什么验证：
- 最小验证动作：

## 4. 原帖溯源
| 帖子标题 | 发布时间 | 原帖链接 | 为什么值得继续看 |
|---|---|---|---|
"""


def analyze_with_ai(client, posts: list, subreddit: str) -> str | None:
    """调用 AI 生成结构化商业情报简报。"""
    if not posts:
        print(f"⚠️ r/{subreddit} 无有效数据，跳过分析。")
        return None

    print(f"🤖 正在调用 AI 商业情报大脑提炼 r/{subreddit}...")

    try:
        response = client.chat.completions.create(
            model=AI_MODEL,
            messages=[{"role": "user", "content": build_analysis_prompt(posts, subreddit)}],
            temperature=0.3,
        )
    except Exception as exc:
        print(f"❌ AI 分析调用失败: {exc}")
        return None

    report_md = response.choices[0].message.content

    print("\n" + "=" * 25 + f" r/{subreddit} 简报 " + "=" * 25 + "\n")
    print(report_md)
    print("\n" + "=" * 60 + "\n")

    return report_md
