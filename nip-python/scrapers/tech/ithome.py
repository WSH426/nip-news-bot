"""IT之家 — 抓取头条"""
from scraper_base import BaseScraper
from config import CATEGORY_TECH


class IthomeScraper(BaseScraper):
    name = "IT之家"
    category = CATEGORY_TECH

    def scrape(self) -> list[dict]:
        items = []
        soup = self.fetch_html("https://www.ithome.com")
        if not soup:
            return items

        for link in soup.select("a[href*='ithome.com/']"):
            title = link.get_text(strip=True)
            href = link.get("href", "")
            if title and len(title) > 10 and "html" in href:
                items.append(self.make_item(
                    title=title,
                    url=href if href.startswith("http") else f"https://www.ithome.com{href}",
                    summary=title,
                ))
            if len(items) >= 5:
                break

        return items[:5]
