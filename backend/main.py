from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from sqlalchemy.orm import Session
from auth import hash_password, verify_password, create_access_token,get_current_user
from fastapi.security import OAuth2PasswordRequestForm
from repositories import expense_repository, user_repository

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


def find_expense(expense_id: int,User_id: int, db: Session):
    expense = expense_repository.get_by_id(db, expense_id)
    if expense is None or expense.user_id != User_id:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@app.post("/expenses", response_model=schemas.ExpenseOut, status_code=201)
def add_expense(data: schemas.ExpenseIn, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):   # maathram 1
    expense = models.Expense(**data.model_dump(), user_id=current_user.id)         # maathram 2
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


@app.get("/expenses", response_model=list[schemas.ExpenseOut])
def list_expenses(category: schemas.Category | None = None, db: Session = Depends(get_db),
                  current_user: models.User = Depends(get_current_user)):

    query = db.query(models.Expense).filter(models.Expense.user_id == current_user.id)
    if category:
        query = query.filter(models.Expense.category == category)
    return query.order_by(models.Expense.expense_date.desc()).all()


# Must stay ABOVE /expenses/{expense_id}
@app.get("/expenses/summary")
def summary(db: Session = Depends(get_db),current_user: models.User = Depends(get_current_user)):
    rows = (db.query(models.Expense.category, func.sum(models.Expense.amount)).filter(models.Expense.user_id == current_user.id)
            .group_by(models.Expense.category).all())
    return {category: round(total, 2) for category, total in rows}


@app.get("/expenses/{expense_id}", response_model=schemas.ExpenseOut)
def get_expense(expense_id: int, db: Session = Depends(get_db),current_user: models.User = Depends(get_current_user)):
    return find_expense(expense_id,current_user.id, db)


@app.put("/expenses/{expense_id}", response_model=schemas.ExpenseOut)
def update_expense(expense_id: int, data: schemas.ExpenseIn, db: Session = Depends(get_db),
                   current_user: models.User = Depends(get_current_user)):
    expense = find_expense(expense_id, current_user.id, db)
    for field, value in data.model_dump().items():
        setattr(expense, field, value)
    db.commit()
    db.refresh(expense)
    return expense


@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int, db: Session = Depends(get_db),
                   current_user: models.User = Depends(get_current_user)):
    db.delete(find_expense(expense_id, current_user.id, db))
    db.commit()
    return {"message": "Expense deleted"}


@app.post("/auth/register", response_model=schemas.UserOut, status_code=201)
def register(data: schemas.UserCreate, db: Session = Depends(get_db)):
    existing = user_repository.get_by_email(db, data.email)
    if existing:
        raise HTTPException(status_code=409, detail="Email already exists")

    user = models.User(
        name=data.name,
        email=data.email,
        hashed_password=hash_password(data.password),
    )
    
    return user_repository.create(db, user)

@app.post("/auth/login", response_model=schemas.Token)
def login(form: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)):
    user = user_repository.get_by_email(db, form.username)

    if user is None or not verify_password(form.password,user.hashed_password):
        raise HTTPException(status_code=401, detail="Wrong email or password")

    token = create_access_token(user.id)
    return {"access_token": token, "token_type": "bearer"}

@app.get("/auth/me", response_model=schemas.UserOut)
def me(current_user: models.User = Depends(get_current_user)):
    return current_user

