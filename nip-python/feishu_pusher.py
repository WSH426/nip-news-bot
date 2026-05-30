"""
Feishu (飞书) message builder — uses interactive card format.
Verified working with Feishu custom bot webhook.
"""
import logging
from datetime import datetime

import requests

from config import FEISHU_WEBHOOK, FEISHU_KEYWORD

logger = logging.getLogger("nip")

CAT_ORDER = ["💹 财经金融", "🔧 科技互联网", "🤖 AI & 开发者", "🔥 今日热搜"]


def _ensure_keyword(text: str) -> str:
    """If a keyword is configured, ensure it appears."""
    if not FEISHU_KEYWORD:
        return text
    if FEISHU_KEYWORD in text:
        return text
    return f"[{FEISHU_KEYWORD}] {text}"


def send_to_feishu(items: list[dict]) -> bool:
    """Send news digest to Feishu as an interactive card."""
    if not items:
        logger.warning("[feishu] No items, skipping")
        return False

    # Group by category
    groups: dict[str, list[dict]] = {}
    for item in items:
        cat = item.get("category", "🔥 今日热搜")
        groups.setdefault(cat, [])
        groups[cat].append(item)

    now = datetime.now()
    today_str = now.strftime("%Y年%m月%d日 %A")
    time_str = now.strftime("%H:%M")
    total = len(items)
    sources = len({i["source"] for i in items})

    elements: list[dict] = []

    # Header
    header_text = (
        f"🌅 早上好！{today_str}\n"
        f"共 **{total}** 条新闻  |  **{sources}** 个来源  |  {time_str}"
    )
    elements.append({"tag": "markdown", "content": _ensure_keyword(header_text)})
    elements.append({"tag": "hr"})

    # Category sections
    for cat in CAT_ORDER:
        cat_items = groups.pop(cat, [])
        if not cat_items:
            continue

        elements.append({"tag": "markdown", "content": f"**{cat}**"})

        for item in cat_items[:8]:
            title = item["title"][:80]
            url = item["url"]
            summary = item.get("summary", "")[:120]
            source = item.get("source", "")

            if summary and summary != title:
                text = f"**[{title}]({url})**\n{summary}\n—— *{source}*"
            else:
                text = f"**[{title}]({url})**\n—— *{source}*"

            elements.append({"tag": "markdown", "content": text})

        elements.append({"tag": "hr"})

    # Remaining categories
    for cat, cat_items in groups.items():
        if not cat_items:
            continue
        elements.append({"tag": "markdown", "content": f"**{cat}**"})
        for item in cat_items[:5]:
            elements.append({
                "tag": "markdown",
                "content": f"**[{item['title'][:80]}]({item['url']})**",
            })
        elements.append({"tag": "hr"})

    # Footer
    elements.append({
        "tag": "note",
        "elements": [
            {"tag": "plain_text", "content": f"NIP 新闻助手 | {today_str} {time_str}"}
        ],
    })

    payload = {
        "msg_type": "interactive",
        "card": {
            "header": {
                "title": {
                    "tag": "plain_text",
                    "content": _ensure_keyword("📰 新闻早报"),
                },
                "template": "blue",
            },
            "elements": elements,
        },
    }

    try:
        resp = requests.post(
            FEISHU_WEBHOOK,
            json=payload,
            timeout=15,
            headers={"Content-Type": "application/json"},
        )
        data = resp.json()
        ok = data.get("StatusCode") == 0 or data.get("code") == 0
        if ok:
            logger.info(f"[feishu] Push OK: {len(items)} items")
            return True
        else:
            logger.error(f"[feishu] Push failed: {data}")
            return False
    except Exception as e:
        logger.error(f"[feishu] Network error: {e}")
        return False


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(message)s")
    test_items = [
        {"title": "NIP 新闻助手部署成功", "url": "https://github.com",
         "summary": "每天早上7:30，16个网站的新闻摘要准时推送", "source": "NIP", "category": "💹 财经金融"},
        {"title": "A股三大指数集体收涨", "url": "https://example.com",
         "summary": "沪指涨1.2%，深成指涨0.8%，创业板指涨1.5%", "source": "东方财富", "category": "💹 财经金融"},
        {"title": "OpenAI发布GPT-5大模型", "url": "https://example.com",
         "summary": "推理能力提升40%，支持百万token上下文", "source": "36氪", "category": "🤖 AI & 开发者"},
        {"title": "微博热搜今日TOP3", "url": "https://example.com",
         "summary": "热门话题新闻汇总", "source": "微博热搜", "category": "🔥 今日热搜"},
    ]
    ok = send_to_feishu(test_items)
    print("Result:", "SUCCESS" if ok else "FAILED")
