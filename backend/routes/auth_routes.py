from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

import models
import schemas
from auth import get_current_user, oauth2_scheme
from database import get_db
from services import auth_service

router = APIRouter()


@router.post("/auth/register", response_model=schemas.UserOut, status_code=201)
def register(data: schemas.UserCreate, db: Session = Depends(get_db)):
    return auth_service.register(db, data)


@router.post("/auth/login", response_model=schemas.Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    return auth_service.login(db, form.username, form.password)


@router.get("/auth/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(get_current_user)):
    return current_user


@router.post("/auth/logout")
def logout(token: str = Depends(oauth2_scheme),
           current_user: models.User = Depends(get_current_user),
           db: Session = Depends(get_db)):
    return auth_service.logout(db, token)