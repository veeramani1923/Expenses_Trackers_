import logging
from fastapi import HTTPException
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

import models
import schemas
from repositories import budget_repository
from repositories import audit_repository


from services import cache

logger = logging.getLogger("uvicorn.error")

def find_budget(db: Session, budget_id: int, user_id: int):
    budget = budget_repository.get_by_id(db, budget_id)
    if budget is None or budget.user_id != user_id:
        raise HTTPException(status_code=404, detail="Budget not found")
    return budget


def save_budget(db: Session, budget: models.Budget):
    try:
        return budget_repository.save(db, budget)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Budget already exists")


def create_budget(db: Session, data: schemas.BudgetIn, user_id: int):
    budget = save_budget(db, models.Budget(**data.model_dump(), user_id=user_id))
    cache.clear_status_cache(user_id)
    audit_repository.create(db, user_id, "created", "budget", budget.id)
    return budget



def update_budget(db: Session, budget_id: int, data: schemas.BudgetIn, user_id: int):
    budget = find_budget(db, budget_id, user_id)
    for field, value in data.model_dump().items():
        setattr(budget, field, value)
    budget = save_budget(db, budget)
    cache.clear_status_cache(user_id)
    audit_repository.create(db, user_id, "updated", "budget", budget_id)
    return budget



def list_budgets(db: Session, user_id: int, month: str):
    return budget_repository.list_by_month(db, user_id, month)


def delete_budget(db: Session, budget_id: int, user_id: int):
    budget_repository.delete(db, find_budget(db, budget_id, user_id))
    cache.clear_status_cache(user_id)
    audit_repository.create(db, user_id, "deleted", "budget", budget_id)
    return {"message": "Budget deleted"}

def get_status(spent: float, limit: float):
    if spent > limit:
        return "EXCEEDED"
    if spent * 100 >= limit * 80:
        return "WARNING"
    return "OK"



def calculate_status(db: Session, user_id: int, month: str):
    spent_map = budget_repository.spent_by_category(db, user_id, month)
    result = []
    for budget in budget_repository.list_by_month(db, user_id, month):
        spent = round(spent_map.get(budget.category, 0), 2)
        result.append({
            "category": budget.category,
            "limit": budget.limit_amount,
            "spent": spent,
            "remaining": round(budget.limit_amount - spent, 2),
            "status": get_status(spent, budget.limit_amount),
        })
    return result

def budget_status(db: Session, user_id: int, month: str):
    cached = cache.get_status_cache(user_id, month)
    if cached is not None:
        logger.info("Cache HIT user=%s month=%s", user_id, month)
        return cached

    logger.info("Cache MISS user=%s month=%s", user_id, month)
    result = calculate_status(db, user_id, month)
    cache.set_status_cache(user_id, month, result)
    return result