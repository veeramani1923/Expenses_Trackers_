from sqlalchemy.orm import Session

import models


def get_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def create(db: Session, user: models.User):
    db.add(user)
    db.commit()
    db.refresh(user)
    return user