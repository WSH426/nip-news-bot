"""网易科技"""
from scraper_base import BaseScraper
from config import CATEGORY_TECH


class NeteaseTechScraper(BaseScraper):
    name = "网易科技"
    category = CATEGORY_TECH

    def scrape(self) -> list[dict]:
        items = []
        soup = self.fetch_html("https://tech.163.com")
        if not soup:
            return items

        for link in soup.select("a[href*='163.com/']"):
            title = link.get_text(strip=True)
            href = link.get("href", "")
            if title and len(title) > 10 and ("article" in href or "tech" in href):
                items.append(self.make_item(
                    title=title,
                    url=href,
                    summary=title,
                ))
            if len(items) >= 5:
                break

        return items[:5]
