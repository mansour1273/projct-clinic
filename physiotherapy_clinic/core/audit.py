# core/audit.py
from sqlalchemy.orm import Session
from models.audit_logs import AuditLog
from fastapi import Request

def log_action(
    db: Session,
    request: Request | None,
    action_type: str,
    entity_type: str,
    entity_id: str | None = None,
    user_id: str | None = None
):
    ip = request.client.host if request and request.client else "unknown"
    log = AuditLog(
        user_id=user_id,
        action_type=action_type,
        entity_type=entity_type,
        entity_id=entity_id,
        ip_address=ip
    )
    db.add(log)
    db.commit()
