"""审计日志辅助 - 记录关键操作到 audit_logs 表"""
from sqlalchemy.orm import Session
from backend.models.crawl_log import AuditLog


def audit_log(db: Session, action: str, user: dict = None, target: str = None, detail: dict = None, ip_address: str = None):
    """写入审计日志，调用异常仅记录不抛错"""
    try:
        al = AuditLog(
            user_id=user.get("user_id") if user else None,
            username=user.get("username") if user else None,
            action=action,
            target=target,
            detail=detail or {},
            ip_address=ip_address,
        )
        db.add(al)
        db.commit()
    except Exception:
        pass  # 审计日志失败不影响主流程
