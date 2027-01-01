from sqlalchemy import func
from sqlalchemy.orm import Session

import models


def get_by_id(db: Session, budget_id: int):
    return db.get(models.Budget, budget_id)


def list_by_month(db: Session, user_id: int, month: str):
    return (db.query(models.Budget)
            .filter(models.Budget.user_id == user_id, models.Budget.month == month)
            .all())


def save(db: Session, budget: models.Budget):   # create and update
    db.add(budget)
    db.flush()  # committed together with the audit log
    db.refresh(budget)
    return budget


def delete(db: Session, budget: models.Budget):
    db.delete(budget)
    db.flush()


def spent_by_category(db: Session, user_id: int, month: str):
    rows = (db.query(models.Expense.category, func.sum(models.Expense.amount))
            .filter(models.Expense.user_id == user_id,
                    func.strftime("%Y-%m", models.Expense.expense_date) == month)
            .group_by(models.Expense.category)
            .all())
    return dict(rows)