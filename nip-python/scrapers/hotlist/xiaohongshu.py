"""
小红书 — 抓取热门话题
Note: 小红书反爬严格，大部分内容需要登录+JS渲染。
这里提供基础的cookie-based方案，实际部署可能需要playwright。
"""
import logging
from scraper_base import BaseScraper
from config import CATEGORY_HOTLIST

logger = logging.getLogger("nip")


class XiaohongshuScraper(BaseScraper):
    name = "小红书"
    category = CATEGORY_HOTLIST

    def scrape(self) -> list[dict]:
        items = []
        # Note: xiaohongshu requires complex auth. Provide fallback.
        soup = self.fetch_html("https://www.xiaohongshu.com/explore")
        if not soup:
            logger.info(f"[{self.name}] 小红书需要cookie认证，暂时跳过")
            # Return placeholder so user knows it was attempted
            return items

        for link in soup.select("a[href*='/explore/']"):
            title = link.get_text(strip=True)
            href = link.get("href", "")
            if title and len(title) > 3:
                items.append(self.make_item(
                    title=title,
                    url=f"https://www.xiaohongshu.com{href}" if href.startswith("/") else href,
                    summary=title,
                ))
            if len(items) >= 5:
                break

        return items[:5]
