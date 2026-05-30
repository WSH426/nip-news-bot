"""
贴吧热议 — API: https://tieba.baidu.com/hottopic/browse/topicList
"""
from scraper_base import BaseScraper
from config import CATEGORY_HOTLIST


class TiebaScraper(BaseScraper):
    name = "贴吧热议"
    category = CATEGORY_HOTLIST

    def scrape(self) -> list[dict]:
        items = []
        soup = self.fetch_html("https://tieba.baidu.com/hottopic/browse/topicList")
        if not soup:
            return items

        for link in soup.select("a[href*='/p/']"):
            title = link.get_text(strip=True)
            href = link.get("href", "")
            if title and len(title) > 2 and "tieba.baidu.com" in href:
                items.append(self.make_item(
                    title=title,
                    url=href,
                    summary=f"贴吧热议: {title}",
                ))
            if len(items) >= 5:
                break

        return items[:5]
