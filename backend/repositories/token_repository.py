from sqlalchemy.orm import Session

import models

def create(db: Session, token: models.UserToken):
    db.add(token)
    db.commit()


def get_by_jti(db: Session, jti: str):
    return db.query(models.UserToken).filter(models.UserToken.jti == jti).first()


def revoke(db: Session, token: models.UserToken):
    token.is_revoked = True
    db.commit()