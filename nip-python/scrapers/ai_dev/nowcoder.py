"""牛客网 — 抓取讨论区热门"""
from scraper_base import BaseScraper
from config import CATEGORY_AI


class NowcoderScraper(BaseScraper):
    name = "牛客网"
    category = CATEGORY_AI

    def scrape(self) -> list[dict]:
        items = []
        soup = self.fetch_html("https://www.nowcoder.com/discuss?type=7&order=0")
        if not soup:
            return items

        for link in soup.select("a[href*='discuss/']"):
            title = link.get_text(strip=True)
            href = link.get("href", "")
            if title and len(title) > 6:
                items.append(self.make_item(
                    title=title,
                    url=f"https://www.nowcoder.com{href}" if href.startswith("/") else href,
                    summary=title,
                ))
            if len(items) >= 5:
                break

        return items[:5]
