"""Gitee — 抓取热门仓库"""
from scraper_base import BaseScraper
from config import CATEGORY_AI


class GiteeScraper(BaseScraper):
    name = "Gitee"
    category = CATEGORY_AI

    def scrape(self) -> list[dict]:
        items = []
        soup = self.fetch_html("https://gitee.com/explore/all")
        if not soup:
            return items

        for link in soup.select("a.title"):
            title = link.get_text(strip=True)
            href = link.get("href", "")
            if title and len(title) > 3 and href.startswith("/"):
                items.append(self.make_item(
                    title=f"Gitee热门: {title}",
                    url=f"https://gitee.com{href}",
                    summary=f"Gitee热门开源项目: {title}",
                ))
            if len(items) >= 5:
                break

        return items[:5]
