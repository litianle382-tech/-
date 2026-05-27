"""APScheduler 定时任务调度"""
import logging
from apscheduler.schedulers.background import BackgroundScheduler
from backend.models import SessionLocal
from backend.services.crawler.feodo import FeodoCrawler
from backend.services.crawler.urlhaus import URLhausCrawler
from backend.services.crawler.threatfox import ThreatFoxCrawler
from backend.services.crawler.alienvault import AlienVaultCrawler

logger = logging.getLogger(__name__)

scheduler = BackgroundScheduler()

CRAWLERS = [
    FeodoCrawler,
    URLhausCrawler,
    ThreatFoxCrawler,
    AlienVaultCrawler,
]


def crawl_all_sources():
    """定时全量爬取（每个爬虫独立session，避免污染）"""
    for crawler_cls in CRAWLERS:
        db = SessionLocal()
        try:
            crawler = crawler_cls(db)
            result = crawler.run()
            logger.info(f"[Scheduler] {crawler_cls.source_name}: {result}")
        except Exception as e:
            logger.error(f"[Scheduler] {crawler_cls.source_name} 失败: {e}")
        finally:
            db.close()


def start_scheduler():
    """启动定时任务调度器"""
    # 每2小时执行一次全量爬取
    scheduler.add_job(
        crawl_all_sources,
        trigger='interval',
        hours=2,
        id='crawl_all',
        name='全量情报采集',
        replace_existing=True,
    )
    # 首次启动后延迟30秒执行一次
    scheduler.add_job(
        crawl_all_sources,
        trigger='date',
        id='crawl_initial',
        name='初始情报采集',
        replace_existing=True,
    )
    scheduler.start()
    logger.info("APScheduler 已启动，定时任务已注册")


def stop_scheduler():
    """停止调度器"""
    scheduler.shutdown(wait=False)
