from fastapi import Depends, FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

import models
import schemas
from auth import get_current_user
from database import Base, engine, get_db
from services import auth_service, expense_service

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
                current_user: models.User = Depends(get_current_user)):
    return expense_service.add_expense(db, data, current_user.id)


@app.get("/expenses", response_model=list[schemas.ExpenseOut])
def list_expenses(category: schemas.Category | None = None, db: Session = Depends(get_db),
                  current_user: models.User = Depends(get_current_user)):
    return expense_service.list_expenses(db, current_user.id, category)


# Must stay ABOVE /expenses/{expense_id}
@app.get("/expenses/summary")
def summary(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return expense_service.summary(db, current_user.id)


@app.get("/expenses/{expense_id}", response_model=schemas.ExpenseOut)
def get_expense(expense_id: int, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    return expense_service.find_expense(db, expense_id, current_user.id)


@app.put("/expenses/{expense_id}", response_model=schemas.ExpenseOut)
def update_expense(expense_id: int, data: schemas.ExpenseIn, db: Session = Depends(get_db),
                   current_user: models.User = Depends(get_current_user)):
    return expense_service.update_expense(db, expense_id, data, current_user.id)


@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int, db: Session = Depends(get_db),
                   current_user: models.User = Depends(get_current_user)):
    return expense_service.delete_expense(db, expense_id, current_user.id)


@app.post("/auth/register", response_model=schemas.UserOut, status_code=201)
def register(data: schemas.UserCreate, db: Session = Depends(get_db)):
    return auth_service.register(db, data)


@app.post("/auth/login", response_model=schemas.Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    return auth_service.login(db, form.username, form.password)


@app.get("/auth/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(get_current_user)):
    return current_user