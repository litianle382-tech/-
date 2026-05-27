"""告警管理 API"""
import csv
import io
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import Response
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_, desc
from typing import Optional

from backend.models import get_db
from backend.models.alert import Alert
from backend.schemas.alert import AlertResponse, AlertListResponse
from backend.middleware.auth import verify_token, require_admin, require_operator
from backend.services.audit import audit_log

router = APIRouter(prefix="/api/alerts", tags=["告警管理"])


@router.get("", response_model=AlertListResponse)
def list_alerts(
    status: Optional[str] = Query(None),
    risk_level: Optional[str] = Query(None),
    ioc_type: Optional[str] = Query(None),
    source: Optional[str] = Query(None),
    keyword: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    user: dict = Depends(verify_token)
):
    query = db.query(Alert)

    if status:
        query = query.filter(Alert.status == status)
    if risk_level:
        query = query.filter(Alert.risk_level == risk_level)
    if ioc_type:
        query = query.filter(Alert.ioc_type == ioc_type)
    if source:
        query = query.filter(Alert.source == source)
    if keyword:
        query = query.filter(or_(
            Alert.ioc_value.like(f'%{keyword}%'),
            Alert.event_type.like(f'%{keyword}%'),
            Alert.description.like(f'%{keyword}%')
        ))

    total = query.count()
    alerts = (query.order_by(desc(Alert.threat_score), desc(Alert.created_at))
              .offset((page - 1) * page_size)
              .limit(page_size)
              .all())

    return AlertListResponse(
        success=True,
        data=[AlertResponse.model_validate(a) for a in alerts],
        total=total,
        page=page,
        page_size=page_size
    )


@router.get("/export/csv")
def export_csv(db: Session = Depends(get_db),
               user: dict = Depends(require_operator)):
    """导出告警为 CSV 报表"""
    alerts = db.query(Alert).order_by(desc(Alert.created_at)).all()
    output = io.StringIO()
    output.write('﻿')
    writer = csv.writer(output)
    writer.writerow(['发现时间', 'IOC类型', 'IOC值', '情报类型', '风险等级',
                     '威胁评分', '情报来源', '处置状态'])
    for a in alerts:
        writer.writerow([
            a.created_at.strftime('%Y-%m-%d %H:%M:%S') if a.created_at else '',
            a.ioc_type, a.ioc_value, a.event_type, a.risk_level,
            a.threat_score, a.source, a.status
        ])
    audit_log(db, 'CSV报表导出', user, f'total={len(alerts)}')
    return Response(
        output.getvalue(),
        media_type="text/csv",
        headers={"Content-disposition": "attachment; filename=TIX_Security_Audit_Report.csv"}
    )


@router.get("/{alert_id}")
def get_alert(alert_id: int, db: Session = Depends(get_db),
              user: dict = Depends(verify_token)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="告警不存在")
    return {"success": True, "data": AlertResponse.model_validate(alert)}


@router.post("/{alert_id}/resolve")
def resolve_alert(alert_id: int, db: Session = Depends(get_db),
                  user: dict = Depends(require_operator)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="告警不存在")
    alert.status = '已处置'
    db.commit()
    audit_log(db, '告警处置', user, f'alert_id={alert_id}', {'ioc': alert.ioc_value, 'ioc_type': alert.ioc_type})
    return {"success": True, "message": "已标记为已处置"}


@router.post("/{alert_id}/false-positive")
def mark_false_positive(alert_id: int, db: Session = Depends(get_db),
                        user: dict = Depends(require_operator)):
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="告警不存在")
    alert.status = '误报'
    db.commit()
    audit_log(db, '标记误报', user, f'alert_id={alert_id}', {'ioc': alert.ioc_value})
    return {"success": True, "message": "已标记为误报"}


@router.post("/batch-resolve")
def batch_resolve(ids: list[int], db: Session = Depends(get_db),
                  user: dict = Depends(require_admin)):
    db.query(Alert).filter(Alert.id.in_(ids)).update(
        {"status": "已处置"}, synchronize_session=False)
    db.commit()
    audit_log(db, '批量处置', user, f'count={len(ids)}', {'ids': ids})
    return {"success": True, "message": f"已批量处置 {len(ids)} 条告警"}
