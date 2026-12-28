from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware

from sqlalchemy.orm import Session
from auth import get_current_user
from fastapi.security import OAuth2PasswordRequestForm
from repositories import expense_repository, user_repository
from services import auth_service, expense_service

import models
import schemas
from database import Base, engine, get_db

Base.metadata.create_all(bind=engine)   # creates the table if missing

app = FastAPI(title="Expense Tracker")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.post("/expenses", response_model=schemas.ExpenseOut, status_code=201)
def add_expense(data: schemas.ExpenseIn, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):   # maathram 1
    expense = models.Expense(**data.model_dump(), user_id=current_user.id)         # maathram 2
    return expense_repository.create(db, expense)

@app.get("/expenses", response_model=list[schemas.ExpenseOut])
def list_expenses(category: schemas.Category | None = None, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    return expense_repository.list_by_user(db, current_user.id, category)

# Must stay ABOVE /expenses/{expense_id}
@app.get("/expenses/summary")
def summary(db: Session = Depends(get_db),current_user: models.User = Depends(get_current_user)):
    rows = expense_repository.summary_by_user(db, current_user.id)
    return {category: round(total, 2) for category, total in rows}


@app.get("/expenses/{expense_id}", response_model=schemas.ExpenseOut)
def get_expense(expense_id: int, db: Session = Depends(get_db),current_user: models.User = Depends(get_current_user)):
    return expense_service.find_expense(db, expense_id, current_user.id)

@app.put("/expenses/{expense_id}", response_model=schemas.ExpenseOut)
def update_expense(expense_id: int, data: schemas.ExpenseIn, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    expense = expense_service.find_expense(db, expense_id, current_user.id)
    for field, value in data.model_dump().items():
        setattr(expense, field, value)
    return expense_repository.update(db, expense)

@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    expense = expense_service.find_expense(db, expense_id, current_user.id)
    expense_repository.delete(db, expense)
    return {"message": "Expense deleted"}


@app.post("/auth/register", response_model=schemas.UserOut, status_code=201)
def register(data: schemas.UserCreate, db: Session = Depends(get_db)):
    return auth_service.register(db, data)

@app.post("/auth/login", response_model=schemas.Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    return auth_service.login(db, form.username, form.password)

@app.get("/auth/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(get_current_user)):
    return current_user