#!/usr/bin/env python3
"""
NIP — News Intelligence Platform (Python Edition)
每日早上 7:30 抓取 16 个网站 → 飞书推送

Usage:
    python main.py              # Start scheduler (daemon mode)
    python main.py --now         # Run once immediately
    python main.py --test        # Test Feishu push only
"""
import argparse
import logging
import sys
import time
from datetime import datetime

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.triggers.cron import CronTrigger

from config import PUSH_TIME_HOUR, PUSH_TIME_MINUTE, TIMEZONE, FEISHU_WEBHOOK
from scraper_base import deduplicate, limit_per_source
from scrapers.finance import FINANCE_SCRAPERS
from scrapers.tech import TECH_SCRAPERS
from scrapers.ai_dev import AI_DEV_SCRAPERS
from scrapers.hotlist import HOTLIST_SCRAPERS
from feishu_pusher import send_to_feishu

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%H:%M:%S",
)
logger = logging.getLogger("nip")

ALL_SCRAPERS = FINANCE_SCRAPERS + TECH_SCRAPERS + AI_DEV_SCRAPERS + HOTLIST_SCRAPERS


def run_all_scrapers() -> list[dict]:
    """Run all scrapers, collect and deduplicate results."""
    all_items: list[dict] = []
    success_count = 0
    fail_count = 0

    logger.info(f"🚀 开始抓取 {len(ALL_SCRAPERS)} 个网站...")
    start = time.time()

    for scraper in ALL_SCRAPERS:
        try:
            items = scraper.scrape()
            if items:
                all_items.extend(items)
                success_count += 1
                logger.info(f"  ✅ {scraper.name}: {len(items)} 条")
            else:
                fail_count += 1
                logger.warning(f"  ⚠️  {scraper.name}: 0 条")
        except Exception as e:
            fail_count += 1
            logger.error(f"  ❌ {scraper.name}: {e}")

    elapsed = time.time() - start
    logger.info(f"📊 抓取完成: {success_count}/{len(ALL_SCRAPERS)} 成功, "
                f"{len(all_items)} 条原始数据 ({elapsed:.1f}s)")

    # Deduplicate & limit
    all_items = deduplicate(all_items)
    all_items = limit_per_source(all_items)
    logger.info(f"📊 去重后: {len(all_items)} 条")

    return all_items


def daily_job():
    """The daily push job — called by scheduler at 7:30 AM."""
    logger.info("=" * 50)
    logger.info(f"📰 每日新闻早报 — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info("=" * 50)

    # Step 1: Scrape
    items = run_all_scrapers()

    if not items:
        logger.warning("⚠️  没有抓取到任何新闻，跳过推送")
        return

    # Step 2: Push to Feishu
    logger.info(f"📱 推送 {len(items)} 条新闻到飞书...")
    ok = send_to_feishu(items)

    if ok:
        logger.info("✅ 每日推送完成!")
    else:
        logger.error("❌ 推送失败")


def main():
    parser = argparse.ArgumentParser(description="NIP News Intelligence Platform")
    parser.add_argument("--now", action="store_true", help="Run once immediately")
    parser.add_argument("--test", action="store_true", help="Test Feishu push with sample data")
    args = parser.parse_args()

    if args.test:
        from feishu_pusher import send_to_feishu
        test_items = [
            {
                "title": "NIP 新闻助手配置成功",
                "url": "https://github.com",
                "summary": "如果你看到这条新闻消息，说明飞书推送配置正确！每天早上7:30将自动推送新闻早报。",
                "source": "NIP System",
                "category": "💹 财经金融",
            },
            {
                "title": "A股三大指数集体走高 - 今日财经新闻",
                "url": "https://example.com",
                "summary": "沪指涨1.2%，深成指涨0.8%，两市成交额突破万亿",
                "source": "东方财富",
                "category": "💹 财经金融",
            },
            {
                "title": "OpenAI发布重大更新 - 科技新闻",
                "url": "https://example.com",
                "summary": "新模型在多项基准测试中超越前代产品",
                "source": "36氪",
                "category": "🤖 AI & 开发者",
            },
            {
                "title": "今日热搜新闻TOP3",
                "url": "https://example.com",
                "summary": "热门话题新闻引爆全网讨论",
                "source": "微博热搜",
                "category": "🔥 今日热搜",
            },
        ]
        ok = send_to_feishu(test_items)
        print("Test result:", "SUCCESS" if ok else "FAILED")
        return

    if args.now:
        logger.info("🔧 模式: 立即执行一次")
        daily_job()
        return

    # ── Scheduler mode ──
    logger.info(f"⏰ NIP 新闻助手启动")
    logger.info(f"   推送时间: 每天 {PUSH_TIME_HOUR:02d}:{PUSH_TIME_MINUTE:02d} ({TIMEZONE})")
    logger.info(f"   飞书Webhook: {FEISHU_WEBHOOK[:40]}...")
    logger.info(f"   数据源: {len(ALL_SCRAPERS)} 个网站")
    logger.info(f"   等待定时触发...\n")

    scheduler = BackgroundScheduler(timezone=TIMEZONE)
    scheduler.add_job(
        daily_job,
        trigger=CronTrigger(hour=PUSH_TIME_HOUR, minute=PUSH_TIME_MINUTE, timezone=TIMEZONE),
        id="daily_push",
        name="每日新闻早报推送",
    )
    scheduler.start()

    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("\n👋 NIP 新闻助手已停止")
        scheduler.shutdown()


if __name__ == "__main__":
    main()
