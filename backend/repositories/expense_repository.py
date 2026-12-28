from sqlalchemy.orm import Session

import models


def get_by_id(db: Session, expense_id: int):
    return db.get(models.Expense, expense_id)


def list_by_user(db: Session, user_id: int, category: str | None):
    query = db.query(models.Expense).filter(models.Expense.user_id == user_id)
    if category:
        query = query.filter(models.Expense.category == category)
    return query.order_by(models.Expense.expense_date.desc()).all()