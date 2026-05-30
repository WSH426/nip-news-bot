"""
雪球网 — 抓取热门文章
URL: https://xueqiu.com
Note: 雪球反爬严格，需要先访问首页获取cookie
"""
import logging
from scraper_base import BaseScraper, _session
from config import CATEGORY_FINANCE

logger = logging.getLogger("nip")


class XueqiuScraper(BaseScraper):
    name = "雪球"
    category = CATEGORY_FINANCE

    def scrape(self) -> list[dict]:
        items = []
        try:
            # Step 1: Visit homepage to get cookies
            _session.get("https://xueqiu.com", timeout=10)

            # Step 2: Use their search/hot API
            api = "https://xueqiu.com/statuses/hot/listV2.json?since_id=-1&size=10"
            resp = _session.get(api, timeout=10, headers={
                "User-Agent": _session.headers.get("User-Agent", ""),
                "Referer": "https://xueqiu.com",
                "X-Requested-With": "XMLHttpRequest",
            })

            if resp.status_code == 200:
                data = resp.json()
                for item in data.get("list", [])[:5]:
                    title = item.get("title", item.get("text", ""))[:80]
                    tid = item.get("id", "")
                    if title:
                        items.append(self.make_item(
                            title=title,
                            url=f"https://xueqiu.com/{tid}",
                            summary=item.get("description", title)[:200],
                        ))
        except Exception as e:
            logger.warning(f"[{self.name}] Error: {e}")

        return items[:5]
