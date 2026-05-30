"""
抖音热榜 — API approach
"""
import logging
from scraper_base import BaseScraper
from config import CATEGORY_HOTLIST

logger = logging.getLogger("nip")


class DouyinScraper(BaseScraper):
    name = "抖音热榜"
    category = CATEGORY_HOTLIST

    def scrape(self) -> list[dict]:
        items = []
        # Douyin hot search API
        api = "https://www.douyin.com/aweme/v1/web/hot/search/list/"
        try:
            resp = self._session.get(api, timeout=10, headers={
                "Referer": "https://www.douyin.com",
                "User-Agent": self._session.headers.get("User-Agent", ""),
            })
            if resp.status_code == 200:
                data = resp.json()
                for item in data.get("data", {}).get("word_list", [])[:5]:
                    word = item.get("word", "")
                    if word:
                        items.append(self.make_item(
                            title=f"🎵 {word}",
                            url=f"https://www.douyin.com/search/{word}",
                            summary=f"抖音热榜: {word} (热度: {item.get('hot_value', '')})",
                        ))
        except Exception as e:
            logger.warning(f"[{self.name}] Error: {e}")

        return items[:5]
