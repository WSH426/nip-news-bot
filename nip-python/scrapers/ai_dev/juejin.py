"""掘金 — 抓取热门文章 (API优先)"""
import logging
from scraper_base import BaseScraper
from config import CATEGORY_AI

logger = logging.getLogger("nip")


class JuejinScraper(BaseScraper):
    name = "掘金"
    category = CATEGORY_AI

    def scrape(self) -> list[dict]:
        items = []
        # Try Juejin recommend API
        api_url = "https://api.juejin.cn/recommend_api/v1/article/recommend_all_feed"
        try:
            resp = self._session.post(
                api_url,
                json={"id_type": 2, "sort_type": 200, "cursor": "0", "limit": 10},
                timeout=10,
                headers={"Content-Type": "application/json"},
            )
            if resp.status_code == 200:
                data = resp.json()
                for item in data.get("data", [])[:5]:
                    info = item.get("item_info", item.get("article_info", {}))
                    title = info.get("title", "")
                    article_id = info.get("article_id", "")
                    if title and article_id:
                        items.append(self.make_item(
                            title=title,
                            url=f"https://juejin.cn/post/{article_id}",
                            summary=info.get("brief_content", title)[:200],
                        ))
                if items:
                    return items[:5]
        except Exception as e:
            logger.warning(f"[{self.name}] API error: {e}")

        # Fallback HTML
        soup = self.fetch_html("https://juejin.cn")
        if soup:
            for link in soup.select("a[href*='/post/']"):
                title = link.get_text(strip=True)
                href = link.get("href", "")
                if title and len(title) > 6:
                    items.append(self.make_item(
                        title=title,
                        url=f"https://juejin.cn{href}" if href.startswith("/") else href,
                        summary=title,
                    ))
                if len(items) >= 5:
                    break

        return items[:5]
