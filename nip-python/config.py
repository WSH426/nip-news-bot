"""
NIP Python — Configuration
"""
import os

# ── Feishu ───────────────────────────────────────────
FEISHU_WEBHOOK = os.getenv(
    "FEISHU_WEBHOOK",
    "https://open.feishu.cn/open-apis/bot/v2/hook/dfe72c6a-1d9e-4856-a9c0-3bf36bd953fa",
)
# Security: leave empty if bot has no security settings
FEISHU_KEYWORD = os.getenv("FEISHU_KEYWORD", "")
FEISHU_SIGNING_SECRET = os.getenv("FEISHU_SIGNING_SECRET", "")

# ── Schedule ─────────────────────────────────────────
PUSH_TIME_HOUR = 7
PUSH_TIME_MINUTE = 30
TIMEZONE = "Asia/Shanghai"

# ── Scraping ─────────────────────────────────────────
REQUEST_TIMEOUT = 15  # seconds
MAX_ITEMS_PER_SOURCE = 5
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/125.0.0.0 Safari/537.36"
)

# ── Category mapping ─────────────────────────────────
CATEGORY_FINANCE = "💹 财经金融"
CATEGORY_TECH = "🔧 科技互联网"
CATEGORY_AI = "🤖 AI & 开发者"
CATEGORY_HOTLIST = "🔥 今日热搜"
