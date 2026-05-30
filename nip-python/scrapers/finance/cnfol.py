"""
中金在线 — 抓取财经要闻
URL: http://www.cnfol.com
"""
from scraper_base import BaseScraper
from config import CATEGORY_FINANCE


class CnfolScraper(BaseScraper):
    name = "中金在线"
    category = CATEGORY_FINANCE

    def scrape(self) -> list[dict]:
        items = []
        soup = self.fetch_html("http://www.cnfol.com")
        if not soup:
            return items

        for link in soup.select("a[href*='cnfol.com']"):
            title = link.get_text(strip=True)
            href = link.get("href", "")
            if title and len(title) > 8 and "http" in href:
                items.append(self.make_item(
                    title=title,
                    url=href,
                    summary=title,
                ))
            if len(items) >= 5:
                break

        return items
