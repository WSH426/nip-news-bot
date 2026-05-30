"""
新浪财经 — 抓取国内财经/美股/A股头条
URL: https://finance.sina.com.cn
"""
from scraper_base import BaseScraper
from config import CATEGORY_FINANCE


class SinaFinanceScraper(BaseScraper):
    name = "新浪财经"
    category = CATEGORY_FINANCE

    def scrape(self) -> list[dict]:
        items = []
        # Sina finance homepage
        soup = self.fetch_html("https://finance.sina.com.cn")
        if not soup:
            return items

        for link in soup.select("a[href*='finance.sina.com.cn']"):
            title = link.get_text(strip=True)
            href = link.get("href", "")
            if title and len(title) > 10 and "http" in href:
                items.append(self.make_item(
                    title=title,
                    url=href,
                    summary=title,
                ))
            if len(items) >= 5:
                break

        return items[:5]
