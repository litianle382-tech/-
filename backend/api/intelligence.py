"""情报采集管理 API"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from datetime import datetime, timezone

from backend.models import get_db
from backend.models.crawl_log import IntelSource, CrawlLog
from backend.middleware.auth import verify_token, require_admin
from backend.services.audit import audit_log
from backend.services.crawler.feodo import FeodoCrawler
from backend.services.crawler.urlhaus import URLhausCrawler
from backend.services.crawler.threatfox import ThreatFoxCrawler
from backend.services.crawler.alienvault import AlienVaultCrawler

router = APIRouter(prefix="/api/intelligence", tags=["情报采集"])

CRAWLERS = {
    'feodo': FeodoCrawler,
    'urlhaus': URLhausCrawler,
    'threatfox': ThreatFoxCrawler,
    'alienvault_otx': AlienVaultCrawler,
}


@router.post("/crawl/all")
def crawl_all(user: dict = Depends(require_admin)):
    """全量爬取所有情报源（每个源独立session）"""
    from backend.models import SessionLocal
    results = {}
    for name, crawler_cls in CRAWLERS.items():
        db = SessionLocal()
        try:
            crawler = crawler_cls(db)
            result = crawler.run()
            results[name] = result

            src = db.query(IntelSource).filter(
                IntelSource.source_name == name).first()
            if src:
                src.last_crawl = datetime.now(timezone.utc)
                src.status = 'active' if result.get('success') else 'error'
                db.commit()
        except Exception as e:
            results[name] = {"success": False, "error": str(e)[:200]}
        finally:
            db.close()
    # 独立 session 写审计日志
    audit_db = SessionLocal()
    try:
        audit_log(audit_db, '全量情报采集', user, 'sources=' + str(list(results.keys())),
                  {k: v.get('new', 0) for k, v in results.items()})
    finally:
        audit_db.close()
    return {"success": True, "data": results}


@router.post("/crawl/{source_name}")
def crawl_source(source_name: str, db: Session = Depends(get_db),
                 user: dict = Depends(require_admin)):
    """手动触发单源爬取"""
    if source_name not in CRAWLERS:
        return {"success": False, "message": f"未知情报源: {source_name}"}

    crawler = CRAWLERS[source_name](db)
    result = crawler.run()

    src = db.query(IntelSource).filter(
        IntelSource.source_name == source_name).first()
    if src:
        src.last_crawl = datetime.now(timezone.utc)
        src.status = 'active' if result.get('success') else 'error'
        db.commit()

    audit_log(db, '单源情报采集', user, source_name, {'result': result})
    return {"success": result.get("success"), "data": result}


@router.get("/sources")
def list_sources(db: Session = Depends(get_db),
                 user: dict = Depends(verify_token)):
    """情报源状态列表"""
    sources = db.query(IntelSource).all()
    return {
        "success": True,
        "data": [{
            "source_name": s.source_name,
            "display_name": s.display_name,
            "last_crawl": s.last_crawl.isoformat() if s.last_crawl else None,
            "ioc_count": s.ioc_count,
            "status": s.status,
            "source_type": s.source_type,
        } for s in sources]
    }


@router.get("/logs")
def crawl_logs(limit: int = 20, db: Session = Depends(get_db),
               user: dict = Depends(verify_token)):
    """爬取日志"""
    logs = (db.query(CrawlLog)
            .order_by(CrawlLog.start_time.desc())
            .limit(limit).all())
    return {
        "success": True,
        "data": [{
            "id": l.id, "source_name": l.source_name,
            "start_time": l.start_time.isoformat() if l.start_time else None,
            "end_time": l.end_time.isoformat() if l.end_time else None,
            "iocs_fetched": l.iocs_fetched, "iocs_new": l.iocs_new,
            "iocs_duplicate": l.iocs_duplicate, "status": l.status,
            "error_message": l.error_message,
        } for l in logs]
    }
