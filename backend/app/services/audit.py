from datetime import datetime
from sqlalchemy.orm import Session
from app import models


def log_action(
    db: Session,
    user: models.User,
    action: str,
    detail: str,
    target_id: int = None,
):
    """记录用户操作审计日志。"""
    if db is None:
        return
    try:
        log = models.AuditLog(
            user_id=user.id if user else None,
            username=user.username if user else "anonymous",
            action=action,
            detail=detail,
            target_id=target_id,
            created_at=datetime.utcnow(),
        )
        db.add(log)
        db.commit()
    except Exception:
        db.rollback()
