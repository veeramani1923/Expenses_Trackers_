from fastapi import HTTPException
from sqlalchemy.orm import Session

from repositories import expense_repository


def find_expense(db: Session, expense_id: int, user_id: int):
    expense = expense_repository.get_by_id(db, expense_id)
    if expense is None or expense.user_id != user_id:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense