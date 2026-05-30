"""硅基流动 — 抓取官方博客/公告"""
from scraper_base import BaseScraper
from config import CATEGORY_AI


class SiliconFlowScraper(BaseScraper):
    name = "硅基流动"
    category = CATEGORY_AI

    def scrape(self) -> list[dict]:
        items = []
        soup = self.fetch_html("https://siliconflow.cn/blog")
        if not soup:
            return items

        for link in soup.select("a[href*='blog']"):
            title = link.get_text(strip=True)
            href = link.get("href", "")
            if title and len(title) > 5:
                items.append(self.make_item(
                    title=title,
                    url=f"https://siliconflow.cn{href}" if href.startswith("/") else href,
                    summary=title,
                ))
            if len(items) >= 5:
                break

        return items[:5]
