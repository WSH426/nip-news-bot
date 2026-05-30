"""
今日头条热榜 — API approach
"""
import logging
from scraper_base import BaseScraper
from config import CATEGORY_HOTLIST

logger = logging.getLogger("nip")


class ToutiaoScraper(BaseScraper):
    name = "今日头条"
    category = CATEGORY_HOTLIST

    def scrape(self) -> list[dict]:
        items = []
        # Toutiao hot list endpoint
        api = "https://www.toutiao.com/hot-event/hot-board/?origin=toutiao_pc"
        data = self.fetch_json(api)
        if not data:
            return items

        for item in data.get("data", [])[:5]:
            title = item.get("Title", item.get("title", ""))
            url = item.get("Url", item.get("ClusterIdStr", ""))
            if title:
                items.append(self.make_item(
                    title=title,
                    url=url if url.startswith("http") else f"https://www.toutiao.com/trending/{url}",
                    summary=f"头条热榜: {title} (热度: {item.get('HotValue', '')})",
                ))

        return items[:5]
