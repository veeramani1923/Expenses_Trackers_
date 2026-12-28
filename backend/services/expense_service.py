import models
import schemas
from fastapi import HTTPException
from sqlalchemy.orm import Session

from repositories import expense_repository


def find_expense(db: Session, expense_id: int, user_id: int):
    expense = expense_repository.get_by_id(db, expense_id)
    if expense is None or expense.user_id != user_id:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


def add_expense(db: Session, data: schemas.ExpenseIn, user_id: int):
    expense = models.Expense(**data.model_dump(), user_id=user_id)
    return expense_repository.create(db, expense)


def list_expenses(db: Session, user_id: int, category: str | None, search: str | None,
                  sort_by: str, order: str, page: int, limit: int):
    items, total = expense_repository.list_by_user(
        db, user_id, category, search, sort_by, order, page, limit)
    return {"items": items, "total": total, "page": page, "limit": limit}


def summary(db: Session, user_id: int):
    rows = expense_repository.summary_by_user(db, user_id)
    return {category: round(total, 2) for category, total in rows}


def update_expense(db: Session, expense_id: int, data: schemas.ExpenseIn, user_id: int):
    expense = find_expense(db, expense_id, user_id)
    for field, value in data.model_dump().items():
        setattr(expense, field, value)
    return expense_repository.update(db, expense)


def delete_expense(db: Session, expense_id: int, user_id: int):
    expense = find_expense(db, expense_id, user_id)
    expense_repository.delete(db, expense)
    return {"message": "Expense deleted"}