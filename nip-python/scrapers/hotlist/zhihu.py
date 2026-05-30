"""知乎热榜 — requires Referer header"""
from scraper_base import BaseScraper
from config import CATEGORY_HOTLIST


class ZhihuScraper(BaseScraper):
    name = "知乎热榜"
    category = CATEGORY_HOTLIST

    def scrape(self) -> list[dict]:
        items = []
        api = "https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=10"
        data = self.fetch_json(api, extra_headers={"Referer": "https://www.zhihu.com"})
        if not data:
            return items

        for item in data.get("data", [])[:5]:
            target = item.get("target", {})
            title = target.get("title", "")
            qid = target.get("id", "")
            if title and qid:
                items.append(self.make_item(
                    title=title,
                    url=f"https://www.zhihu.com/question/{qid}",
                    summary=target.get("excerpt", title)[:200],
                ))

        return items[:5]
