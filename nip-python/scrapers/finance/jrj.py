"""
金融界 — 抓取要闻
URL: https://www.jrj.com.cn
"""
from scraper_base import BaseScraper
from config import CATEGORY_FINANCE


class JRJScraper(BaseScraper):
    name = "金融界"
    category = CATEGORY_FINANCE

    def scrape(self) -> list[dict]:
        items = []
        soup = self.fetch_html("https://www.jrj.com.cn")
        if not soup:
            return items

        # Try multiple selectors
        selectors = [
            "a[href*='jrj.com.cn']",
            ".news-list a",
            ".hot-news a",
            ".jrj-main-news a",
        ]
        seen = set()
        for sel in selectors:
            for link in soup.select(sel):
                title = link.get_text(strip=True)
                href = link.get("href", "")
                if title and len(title) > 10 and href not in seen:
                    seen.add(href)
                    items.append(self.make_item(
                        title=title,
                        url=href if href.startswith("http") else f"https://www.jrj.com.cn{href}",
                        summary=title,
                    ))
            if len(items) >= 5:
                break

        return items[:5]
