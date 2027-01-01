from sqlalchemy.orm import Session
from sqlalchemy import func
import models


def get_by_id(db: Session, expense_id: int):
    return db.get(models.Expense, expense_id)


def list_by_user(db: Session, user_id: int, category: str | None, search: str | None,
                 sort_by: str, order: str, page: int, limit: int):
    query = db.query(models.Expense).filter(models.Expense.user_id == user_id)
    if category:
        query = query.filter(models.Expense.category == category)
    if search:
        query = query.filter(models.Expense.title.icontains(search, autoescape=True))
    total = query.count()

    column = getattr(models.Expense, sort_by)
    column = column.asc() if order == "asc" else column.desc()
    items = (query.order_by(column, models.Expense.id.desc())
             .offset((page - 1) * limit).limit(limit).all())
    return items, total

def create(db: Session, expense: models.Expense):
    db.add(expense)
    db.flush()  # committed together with the audit log
    db.refresh(expense)
    return expense


def update(db: Session, expense: models.Expense):
    db.flush()
    db.refresh(expense)
    return expense

def delete(db: Session, expense: models.Expense):
    db.delete(expense)
    db.flush()


def summary_by_user(db: Session, user_id: int):
    return (db.query(models.Expense.category, func.sum(models.Expense.amount))
            .filter(models.Expense.user_id == user_id)
            .group_by(models.Expense.category).all())


def list_by_month(db: Session, user_id: int, month: str):
    return (db.query(models.Expense)
            .filter(models.Expense.user_id == user_id,
                    func.strftime("%Y-%m", models.Expense.expense_date) == month)
            .order_by(models.Expense.expense_date)
            .all())