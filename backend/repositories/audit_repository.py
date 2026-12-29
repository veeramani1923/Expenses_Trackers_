from sqlalchemy.orm import Session

import models


def create(db: Session, user_id: int, action: str, record_type: str, record_id: int):
    log = models.AuditLog(user_id=user_id, action=action,
                          record_type=record_type, record_id=record_id)
    db.add(log)
    db.commit()