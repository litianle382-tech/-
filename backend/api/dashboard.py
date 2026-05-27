"""仪表盘统计 API"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, text

from backend.models import get_db
from backend.models.alert import Alert
from backend.middleware.auth import verify_token

router = APIRouter(prefix="/api/dashboard", tags=["仪表盘"])


@router.get("/stats")
def get_stats(db: Session = Depends(get_db),
              user: dict = Depends(verify_token)):
    total = db.query(func.count(Alert.id)).scalar() or 0
    unresolved = db.query(func.count(Alert.id)).filter(
        Alert.status == '待处理').scalar() or 0
    high_risk = db.query(func.count(Alert.id)).filter(
        Alert.risk_level.in_(['高危', '严重']),
        Alert.status == '待处理'
    ).scalar() or 0
    resolved = db.query(func.count(Alert.id)).filter(
        Alert.status == '已处置').scalar() or 0
    false_positive = db.query(func.count(Alert.id)).filter(
        Alert.status == '误报').scalar() or 0

    return {
        "success": True,
        "data": {
            "total": total,
            "unresolved": unresolved,
            "high_risk": high_risk,
            "resolved": resolved,
            "false_positive": false_positive,
            "resolution_rate": round(resolved / total * 100, 1) if total > 0 else 0
        }
    }


@router.get("/trend")
def get_trend(days: int = 7, db: Session = Depends(get_db),
              user: dict = Depends(verify_token)):
    """近N天告警趋势"""
    raw = db.query(
        func.date_format(Alert.created_at, '%Y-%m-%d').label('day'),
        func.count(Alert.id).label('count')
    ).filter(
        Alert.created_at >= func.date_sub(func.now(), text(f'INTERVAL {days} DAY'))
    ).group_by(text('day')).order_by(text('day')).all()

    return {"success": True, "data": [{"date": r[0], "count": r[1]} for r in raw]}


@router.get("/top-sources")
def top_sources(db: Session = Depends(get_db),
                user: dict = Depends(verify_token)):
    """情报源Top统计"""
    raw = db.query(Alert.source, func.count(Alert.id).label('cnt')) \
        .group_by(Alert.source).order_by(func.count(Alert.id).desc()).limit(10).all()
    return {"success": True, "data": [{"source": r[0], "count": r[1]} for r in raw]}


@router.get("/risk-distribution")
def risk_distribution(db: Session = Depends(get_db),
                      user: dict = Depends(verify_token)):
    """风险等级分布"""
    raw = db.query(Alert.risk_level, func.count(Alert.id).label('cnt')) \
        .group_by(Alert.risk_level).all()
    return {"success": True, "data": [{"level": r[0], "count": r[1]} for r in raw]}
