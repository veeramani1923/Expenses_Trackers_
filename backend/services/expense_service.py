import logging

from celery_app import send_budget_email

from fastapi import HTTPException
from sqlalchemy.orm import Session
import csv
import io
import models
import schemas
from repositories import expense_repository
from services import budget_service                      
from repositories import audit_repository
from services import cache

def find_expense(db: Session, expense_id: int, user_id: int):
    expense = expense_repository.get_by_id(db, expense_id)
    if expense is None or expense.user_id != user_id:
        raise HTTPException(status_code=404, detail="Expense not found")
    return expense


def add_warning(db: Session, expense: models.Expense):   
    month = expense.expense_date.strftime("%Y-%m")
    for item in budget_service.budget_status(db, expense.user_id, month):
        if item["category"] == expense.category and item["status"] == "EXCEEDED":
            expense.warning = f"Budget exceeded for {expense.category} ({month})"
    return expense

def get_exceeded(db: Session, user_id: int, category: str, month: str):
    for item in budget_service.calculate_status(db, user_id, month):
        if item["category"] == category and item["status"] == "EXCEEDED":
            return item
    return None


def send_alert(db: Session, user_id: int, month: str, item: dict):
    user = db.get(models.User, user_id)
    try:
        send_budget_email.apply_async(
            args=[user.email, item["category"], month, item["limit"], item["spent"]],
            retry=False)
    except Exception:
        logging.getLogger("uvicorn.error").warning("Could not queue budget email")

def add_expense(db: Session, data: schemas.ExpenseIn, user_id: int):
    month = data.expense_date.strftime("%Y-%m")
    before = get_exceeded(db, user_id, data.category, month)
    expense = models.Expense(**data.model_dump(), user_id=user_id)
    expense = expense_repository.create(db, expense)
    cache.clear_status_cache(user_id)
    audit_repository.create(db, user_id, "created", "expense", expense.id)
    after = get_exceeded(db, user_id, data.category, month)
    if before is None and after is not None:
        send_alert(db, user_id, month, after)
    return add_warning(db, expense)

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
    month = data.expense_date.strftime("%Y-%m")
    before = get_exceeded(db, user_id, data.category, month)
    for field, value in data.model_dump().items():
        setattr(expense, field, value)
    expense = expense_repository.update(db, expense)
    cache.clear_status_cache(user_id)
    audit_repository.create(db, user_id, "updated", "expense", expense_id)
    after = get_exceeded(db, user_id, data.category, month)
    if before is None and after is not None:
        send_alert(db, user_id, month, after)
    return add_warning(db, expense)

def delete_expense(db: Session, expense_id: int, user_id: int):
    expense = find_expense(db, expense_id, user_id)
    expense_repository.delete(db, expense)
    cache.clear_status_cache(user_id)
    audit_repository.create(db, user_id, "deleted", "expense", expense_id)
    return {"message": "Expense deleted"}

def export_csv(db: Session, user_id: int, month: str):
    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow(["date", "title", "category", "amount"])
    for e in expense_repository.list_by_month(db, user_id, month):
        writer.writerow([e.expense_date, e.title, e.category, e.amount])
    return output.getvalue()