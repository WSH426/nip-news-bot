"""
Base scraper utilities — HTTP fetching, HTML parsing, dedup.
"""
import hashlib
import logging
import re
import time
from typing import Optional
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

from config import REQUEST_TIMEOUT, USER_AGENT, MAX_ITEMS_PER_SOURCE

logger = logging.getLogger("nip")

# Shared session with retry
_session = requests.Session()
_session.headers.update({
    "User-Agent": USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
})


class BaseScraper:
    """Shared logic for all site scrapers."""

    name: str = "base"
    category: str = ""

    @property
    def _session(self):
        """Access the shared HTTP session."""
        return _session

    def fetch_html(self, url: str, timeout: int = REQUEST_TIMEOUT) -> Optional[BeautifulSoup]:
        """Fetch URL and return BeautifulSoup object, or None on failure."""
        try:
            resp = _session.get(url, timeout=timeout)
            resp.encoding = resp.apparent_encoding or "utf-8"
            if resp.status_code != 200:
                logger.warning(f"[{self.name}] HTTP {resp.status_code} for {url}")
                return None
            return BeautifulSoup(resp.text, "lxml")
        except Exception as e:
            logger.warning(f"[{self.name}] Fetch error: {e}")
            return None

    def fetch_json(self, url: str, timeout: int = REQUEST_TIMEOUT, extra_headers: dict = None) -> Optional[dict]:
        """Fetch JSON API endpoint with optional extra headers."""
        try:
            headers = {"Accept": "application/json, */*"}
            if extra_headers:
                headers.update(extra_headers)
            resp = _session.get(url, timeout=timeout, headers=headers)
            if resp.status_code != 200:
                logger.warning(f"[{self.name}] JSON HTTP {resp.status_code} for {url}")
                return None
            return resp.json()
        except Exception as e:
            logger.warning(f"[{self.name}] JSON fetch error: {e}")
            return None

    def scrape(self) -> list[dict]:
        """Override in subclass. Return list of news items."""
        raise NotImplementedError

    def make_item(
        self,
        title: str,
        url: str,
        summary: str = "",
        source: str = "",
    ) -> dict:
        """Create a standardized news item dict."""
        return {
            "title": self._clean_text(title),
            "url": self._normalize_url(url),
            "summary": self._clean_text(summary)[:200],
            "source": source or self.name,
            "category": self.category,
            "id": hashlib.md5(url.encode()).hexdigest()[:12],
        }

    @staticmethod
    def _clean_text(text: str) -> str:
        text = re.sub(r"\s+", " ", text).strip()
        return text

    @staticmethod
    def _normalize_url(url: str) -> str:
        url = re.sub(r"\?utm_.*", "", url)
        url = re.sub(r"&utm_.*", "", url)
        return url


def deduplicate(items: list[dict]) -> list[dict]:
    """Dedup by URL, keep unique items."""
    seen = set()
    result = []
    for item in items:
        key = item["url"]
        if key not in seen:
            seen.add(key)
            result.append(item)
            if len(result) >= MAX_ITEMS_PER_SOURCE * 20:  # overall cap
                break
    return result


def limit_per_source(items: list[dict], max_n: int = MAX_ITEMS_PER_SOURCE) -> list[dict]:
    """Limit items per source to max_n."""
    from collections import defaultdict
    counts = defaultdict(int)
    result = []
    for item in items:
        src = item.get("source", "")
        if counts[src] < max_n:
            counts[src] += 1
            result.append(item)
    return result
