"""STIX 2.1 导入导出 API"""
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from backend.models import get_db
from backend.models.alert import Alert
from backend.middleware.auth import verify_token, require_admin
from backend.services.stix_converter import build_stix_bundle, parse_stix_bundle
from backend.services.audit import audit_log
from backend.services.crawler.base import BaseCrawler

router = APIRouter(prefix="/api/stix", tags=["STIX 2.1"])


@router.get("/export")
def export_stix_bundle(
    status: str = None,
    limit: int = 100,
    db: Session = Depends(get_db),
    user: dict = Depends(verify_token)
):
    """导出 STIX 2.1 Bundle JSON"""
    query = db.query(Alert)
    if status:
        query = query.filter(Alert.status == status)
    alerts = query.order_by(Alert.threat_score.desc()).limit(limit).all()

    if not alerts:
        raise HTTPException(status_code=404, detail="无数据可导出")

    bundle = build_stix_bundle(alerts)
    # 回写 stix_id
    db.commit()
    return JSONResponse(content=bundle)


@router.get("/export/{alert_id}")
def export_single_stix(alert_id: int, db: Session = Depends(get_db),
                       user: dict = Depends(verify_token)):
    """导出单条告警为 STIX Indicator"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="告警不存在")

    from backend.services.stix_converter import alert_to_stix_indicator
    indicator = alert_to_stix_indicator(alert)
    alert.stix_id = indicator["id"]
    db.commit()
    return JSONResponse(content=indicator)


@router.post("/import")
async def import_stix_bundle(
    request: Request,
    db: Session = Depends(get_db),
    user: dict = Depends(require_admin)
):
    """导入 STIX 2.1 Bundle JSON"""
    bundle = await request.json()
    items = parse_stix_bundle(bundle)
    if not items:
        raise HTTPException(status_code=400, detail="未解析到有效的 Indicator 对象")

    # 复用基类去重入库逻辑
    class STIXImporter(BaseCrawler):
        source_name = "stix_import"

        def fetch(self):
            return items

    importer = STIXImporter(db)
    stats = importer.run()
    audit_log(db, 'STIX导入', user, f'new={stats.get("new",0)}', stats)
    return {"success": True, "message": f"导入完成: 新增 {stats.get('new', 0)} 条", "data": stats}
