from sqlalchemy.orm import Session
from app.models import AuditLog, User

def record_audit(db: Session, user: User | None, action: str, entity_type: str, entity_id: str | int | None = None, detail: str | None = None):
    db.add(AuditLog(user_id=user.id if user else None, action=action, entity_type=entity_type, entity_id=str(entity_id) if entity_id is not None else None, detail=detail))
