from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

import models
import schemas
from auth import get_current_user
from database import get_db
from services import budget_service

router = APIRouter()

MONTH = r"^\d{4}-(0[1-9]|1[0-2])$"


@router.post("/budgets", response_model=schemas.BudgetOut, status_code=201)
def create_budget(data: schemas.BudgetIn, db: Session = Depends(get_db),
                  current_user: models.User = Depends(get_current_user)):
    return budget_service.create_budget(db, data, current_user.id)


@router.get("/budgets", response_model=list[schemas.BudgetOut])
def list_budgets(month: str = Query(pattern=MONTH), db: Session = Depends(get_db),
                 current_user: models.User = Depends(get_current_user)):
    return budget_service.list_budgets(db, current_user.id, month)


@router.get("/budgets/status")
def budget_status(month: str = Query(pattern=MONTH), db: Session = Depends(get_db),
                  current_user: models.User = Depends(get_current_user)):
    return budget_service.budget_status(db, current_user.id, month)


@router.put("/budgets/{budget_id}", response_model=schemas.BudgetOut)
def update_budget(budget_id: int, data: schemas.BudgetIn, db: Session = Depends(get_db),
                  current_user: models.User = Depends(get_current_user)):
    return budget_service.update_budget(db, budget_id, data, current_user.id)


@router.delete("/budgets/{budget_id}")
def delete_budget(budget_id: int, db: Session = Depends(get_db),
                  current_user: models.User = Depends(get_current_user)):
    return budget_service.delete_budget(db, budget_id, current_user.id)