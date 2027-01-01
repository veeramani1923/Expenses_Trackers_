from sqlalchemy.orm import Session
from sqlalchemy import func
import models


def get_by_email(db: Session, email: str):
    return db.query(models.User).filter(func.lower(models.User.email) == email.lower()).first()

def create(db: Session, user: models.User):
    db.add(user)
    db.commit()
    db.refresh(user)
    return user