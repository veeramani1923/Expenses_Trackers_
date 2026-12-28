from fastapi import HTTPException
from sqlalchemy.orm import Session

import models
import schemas
from auth import hash_password, verify_password, create_access_token
from repositories import user_repository


def register(db: Session, data: schemas.UserCreate):
    if user_repository.get_by_email(db, data.email):
        raise HTTPException(status_code=409, detail="Email already exists")

    user = models.User(
        name=data.name,
        email=data.email,
        hashed_password=hash_password(data.password),
    )
    return user_repository.create(db, user)


def login(db: Session, email: str, password: str):
    user = user_repository.get_by_email(db, email)
    if user is None or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="Wrong email or password")

    token = create_access_token(user.id)
    return {"access_token": token, "token_type": "bearer"}