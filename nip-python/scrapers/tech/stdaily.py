"""中国科技网"""
from scraper_base import BaseScraper
from config import CATEGORY_TECH


class StdailyScraper(BaseScraper):
    name = "中国科技网"
    category = CATEGORY_TECH

    def scrape(self) -> list[dict]:
        items = []
        soup = self.fetch_html("http://www.stdaily.com")
        if not soup:
            return items
        for link in soup.select("a[href]"):
            title = link.get_text(strip=True)
            href = link.get("href", "")
            if title and len(title) > 10 and "stdaily.com" in href:
                items.append(self.make_item(
                    title=title,
                    url=href if href.startswith("http") else f"http://www.stdaily.com{href}",
                    summary=title,
                ))
            if len(items) >= 5:
                break
        return items[:5]
