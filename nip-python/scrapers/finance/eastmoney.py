"""
东方财富网 — 抓取首页头条/要闻
URL: https://www.eastmoney.com
API: https://push2.eastmoney.com/api/qt/ulist.np/get (JSON)
"""
import logging
from scraper_base import BaseScraper
from config import CATEGORY_FINANCE

logger = logging.getLogger("nip")


class EastMoneyScraper(BaseScraper):
    name = "东方财富"
    category = CATEGORY_FINANCE

    def scrape(self) -> list[dict]:
        items = []
        # Try JSON API first (more reliable)
        api_url = (
            "https://push2.eastmoney.com/api/qt/ulist.np/get?"
            "fltt=2&invt=2&fields=f3,f12,f14,f17&"
            "secids=1.000001,1.000300,0.399001,100.NDX,100.DJIA"
        )
        try:
            data = self.fetch_json(api_url)
            if data and "data" in data:
                for row in data["data"].get("diff", [])[:5]:
                    name = row.get("f14", "")
                    code = row.get("f12", "")
                    pct = row.get("f3", "")
                    if name:
                        items.append(self.make_item(
                            title=f"{name}({code}) 涨跌幅: {pct}%",
                            url=f"https://quote.eastmoney.com/{code}.html",
                            summary=f"实时行情: {name} {pct}%",
                        ))
        except Exception as e:
            logger.warning(f"[{self.name}] API error: {e}")

        # HTML fallback: homepage headlines
        soup = self.fetch_html("https://www.eastmoney.com")
        if soup:
            for link in soup.select("a[href*='eastmoney.com/a/']")[:5]:
                title = link.get_text(strip=True)
                href = link.get("href", "")
                if title and len(title) > 8 and href:
                    items.append(self.make_item(
                        title=title,
                        url=href,
                        summary=title,
                    ))

        return items[:5]
