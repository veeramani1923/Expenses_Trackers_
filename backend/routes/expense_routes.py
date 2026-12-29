from fastapi import APIRouter, Depends, Query, Response
from sqlalchemy.orm import Session

import models
import schemas
from auth import get_current_user
from database import get_db
from services import expense_service

router = APIRouter()


@router.post("/expenses", response_model=schemas.ExpenseSaved, status_code=201)
def add_expense(data: schemas.ExpenseIn, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    return expense_service.add_expense(db, data, current_user.id)


@router.get("/expenses", response_model=schemas.ExpensePage)
def list_expenses(category: schemas.Category | None = None,
                  search: str | None = None,
                  sort_by: schemas.SortBy = "expense_date",
                  order: schemas.Order = "desc",
                  page: int = Query(1, ge=1),
                  limit: int = Query(10, ge=1, le=50),
                  db: Session = Depends(get_db),
                  current_user: models.User = Depends(get_current_user)):
    return expense_service.list_expenses(
        db, current_user.id, category, search, sort_by, order, page, limit)


# Must stay ABOVE /expenses/{expense_id}
@router.get("/expenses/summary")
def summary(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return expense_service.summary(db, current_user.id)

@router.get("/expenses/export")
def export_expenses(month: str = Query(pattern=r"^\d{4}-(0[1-9]|1[0-2])$"),
                    db: Session = Depends(get_db),
                    current_user: models.User = Depends(get_current_user)):
    content = expense_service.export_csv(db, current_user.id, month)
    return Response(content, media_type="text/csv",
                    headers={"Content-Disposition": f'attachment; filename="expenses-{month}.csv"'})

@router.get("/expenses/{expense_id}", response_model=schemas.ExpenseOut)
def get_expense(expense_id: int, db: Session = Depends(get_db),
                current_user: models.User = Depends(get_current_user)):
    return expense_service.find_expense(db, expense_id, current_user.id)


@router.put("/expenses/{expense_id}", response_model=schemas.ExpenseSaved)
def update_expense(expense_id: int, data: schemas.ExpenseIn, db: Session = Depends(get_db),
                   current_user: models.User = Depends(get_current_user)):
    return expense_service.update_expense(db, expense_id, data, current_user.id)


@router.delete("/expenses/{expense_id}")
def delete_expense(expense_id: int, db: Session = Depends(get_db),
                   current_user: models.User = Depends(get_current_user)):
    return expense_service.delete_expense(db, expense_id, current_user.id)