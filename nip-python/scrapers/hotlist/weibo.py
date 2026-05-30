"""微博热搜 — requires Referer header"""
from scraper_base import BaseScraper
from config import CATEGORY_HOTLIST


class WeiboScraper(BaseScraper):
    name = "微博热搜"
    category = CATEGORY_HOTLIST

    def scrape(self) -> list[dict]:
        items = []
        api = "https://weibo.com/ajax/side/hotSearch"
        data = self.fetch_json(api, extra_headers={
            "Referer": "https://weibo.com",
            "X-Requested-With": "XMLHttpRequest",
        })
        if not data:
            return items

        for item in data.get("data", {}).get("realtime", [])[:5]:
            word = item.get("word", "")
            if word:
                items.append(self.make_item(
                    title=f"{word}",
                    url=f"https://s.weibo.com/weibo?q={word}",
                    summary=f"微博热搜: {word} (热度: {item.get('num', '')})",
                ))

        return items[:5]
