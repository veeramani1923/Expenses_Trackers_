from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import func
from sqlalchemy.orm import Session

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


def find_expense(expense_id: int, db: Session):
    expense = db.get(models.Expense, expense_id)
    if expense is None:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


@app.post("/expenses", response_model=schemas.ExpenseOut, status_code=201)
def add_expense(data: schemas.ExpenseIn, db: Session = Depends(get_db)):
    expense = models.Expense(**data.model_dump())
    db.add(expense)
    db.commit()
    db.refresh(expense)     # reads back the new id
    return expense


@app.get("/expenses", response_model=list[schemas.ExpenseOut])
def list_expenses(category: schemas.Category | None = None, db: Session = Depends(get_db)):
    query = db.query(models.Expense)
    if category:
        query = query.filter(models.Expense.category == category)
    return query.order_by(models.Expense.expense_date.desc()).all()


# Must stay ABOVE /expenses/{expense_id}
@app.get("/expenses/summary")
def summary(db: Session = Depends(get_db)):
    rows = (db.query(models.Expense.category, func.sum(models.Expense.amount))
            .group_by(models.Expense.category).all())
    return {category: round(total, 2) for category, total in rows}


@app.get("/expenses/{expense_id}", response_model=schemas.ExpenseOut)
def get_expense(expense_id: int, db: Session = Depends(get_db)):
    return find_expense(expense_id, db)


@app.put("/expenses/{expense_id}", response_model=schemas.ExpenseOut)
def update_expense(expense_id: int, data: schemas.ExpenseIn, db: Session = Depends(get_db)):
    expense = find_expense(expense_id, db)
    for field, value in data.model_dump().items():
        setattr(expense, field, value)
    db.commit()
    db.refresh(expense)
    return expense


@app.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    db.delete(find_expense(expense_id, db))
    db.commit()
    return {"message": "Expense deleted"}