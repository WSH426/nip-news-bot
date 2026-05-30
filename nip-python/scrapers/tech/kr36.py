"""36氪 — 抓取快讯/热门 (优先使用API)"""
import logging
from scraper_base import BaseScraper
from config import CATEGORY_TECH

logger = logging.getLogger("nip")


class KR36Scraper(BaseScraper):
    name = "36氪"
    category = CATEGORY_TECH

    def scrape(self) -> list[dict]:
        items = []
        # API approach: 36kr newsflash
        api_url = "https://gateway.36kr.com/api/mis/newsflash/lastyear"
        try:
            resp = self._session.post(
                api_url,
                json={"page": 1, "pageSize": 10},
                timeout=10,
                headers={"Content-Type": "application/json"},
            )
            if resp.status_code == 200:
                data = resp.json()
                for item in data.get("data", {}).get("items", [])[:5]:
                    title = item.get("title", "")
                    url = item.get("news_url", item.get("share_url", ""))
                    if title and url:
                        items.append(self.make_item(
                            title=title,
                            url=url,
                            summary=item.get("description", title)[:200],
                        ))
                if items:
                    return items[:5]
        except Exception as e:
            logger.warning(f"[{self.name}] API error: {e}")

        # Fallback: HTML scrape
        soup = self.fetch_html("https://36kr.com/newsflashes")
        if soup:
            for link in soup.select("a[href*='/p/']"):
                title = link.get_text(strip=True)
                href = link.get("href", "")
                if title and len(title) > 8:
                    items.append(self.make_item(
                        title=title,
                        url=f"https://36kr.com{href}" if href.startswith("/") else href,
                        summary=title,
                    ))
                if len(items) >= 5:
                    break

        return items[:5]
