"""MITRE ATT&CK API"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.models import get_db
from backend.models.attack_pattern import AttackPattern
from backend.models.alert import Alert
from backend.middleware.auth import verify_token, require_operator
from backend.services.attck_mapper import map_threat_to_techniques
from backend.services.audit import audit_log

router = APIRouter(prefix="/api/attack", tags=["ATT&CK"])


@router.get("/tactics")
def list_tactics(user: dict = Depends(verify_token)):
    """ATT&CK 14个战术阶段"""
    tactics = [
        {"id": "TA0043", "name": "Reconnaissance", "cn_name": "侦察"},
        {"id": "TA0042", "name": "Resource Development", "cn_name": "资源开发"},
        {"id": "TA0001", "name": "Initial Access", "cn_name": "初始访问"},
        {"id": "TA0002", "name": "Execution", "cn_name": "执行"},
        {"id": "TA0003", "name": "Persistence", "cn_name": "持久化"},
        {"id": "TA0004", "name": "Privilege Escalation", "cn_name": "提权"},
        {"id": "TA0005", "name": "Defense Evasion", "cn_name": "防御规避"},
        {"id": "TA0006", "name": "Credential Access", "cn_name": "凭据访问"},
        {"id": "TA0007", "name": "Discovery", "cn_name": "发现"},
        {"id": "TA0008", "name": "Lateral Movement", "cn_name": "横向移动"},
        {"id": "TA0009", "name": "Collection", "cn_name": "收集"},
        {"id": "TA0011", "name": "Command and Control", "cn_name": "命令与控制"},
        {"id": "TA0010", "name": "Exfiltration", "cn_name": "数据渗出"},
        {"id": "TA0040", "name": "Impact", "cn_name": "影响"},
    ]
    return {"success": True, "data": tactics}


@router.get("/techniques")
def list_techniques(tactic: str = None, db: Session = Depends(get_db),
                    user: dict = Depends(verify_token)):
    """获取 ATT&CK 技术列表"""
    query = db.query(AttackPattern)
    if tactic:
        query = query.filter(AttackPattern.tactic == tactic)
    techniques = query.order_by(AttackPattern.technique_id).all()
    return {
        "success": True,
        "data": [{
            "id": t.id, "technique_id": t.technique_id,
            "name": t.name, "tactic": t.tactic,
            "description": t.description,
            "platforms": t.platforms,
        } for t in techniques]
    }


@router.get("/matrix")
def get_matrix(db: Session = Depends(get_db),
               user: dict = Depends(verify_token)):
    """ATT&CK 矩阵热力图数据: 战术 x 技术 x 关联告警数"""
    techniques = db.query(AttackPattern).all()
    tactic_order = ["TA0043", "TA0042", "TA0001", "TA0002", "TA0003",
                    "TA0004", "TA0005", "TA0006", "TA0007", "TA0008",
                    "TA0009", "TA0011", "TA0010", "TA0040"]

    # 统计每个技术关联的告警数
    from sqlalchemy import func
    counts = dict(
        db.query(Alert.attack_pattern_id, func.count(Alert.id))
        .filter(Alert.attack_pattern_id.isnot(None))
        .group_by(Alert.attack_pattern_id).all()
    )

    matrix = []
    for t in techniques:
        if t.tactic in tactic_order:
            matrix.append({
                "technique_id": t.technique_id,
                "name": t.name,
                "tactic": t.tactic,
                "alert_count": counts.get(t.id, 0),
            })

    return {"success": True, "data": matrix}


@router.post("/map/{alert_id}")
def map_alert_to_attack(alert_id: int, db: Session = Depends(get_db),
                        user: dict = Depends(require_operator)):
    """将告警映射到 ATT&CK 技术"""
    alert = db.query(Alert).filter(Alert.id == alert_id).first()
    if not alert:
        return {"success": False, "message": "告警不存在"}

    technique_ids = map_threat_to_techniques(
        alert.event_type, alert.tags or [])

    # 查找对应的 attack_pattern
    matched = []
    if technique_ids:
        patterns = (db.query(AttackPattern)
                    .filter(AttackPattern.technique_id.in_(technique_ids))
                    .all())
        if patterns:
            alert.attack_pattern_id = patterns[0].id
            db.commit()
            matched = [{
                "technique_id": p.technique_id,
                "name": p.name,
                "tactic": p.tactic
            } for p in patterns]

    audit_log(db, 'ATT&CK映射', user, f'alert_id={alert_id}', {'matched': matched})
    return {"success": True, "data": {"alert_id": alert_id, "matched": matched}}
