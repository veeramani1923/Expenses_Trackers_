from datetime import date
from typing import Literal
from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

Category = Literal["Food", "Travel", "Bills", "Other"]

SortBy = Literal["title", "amount", "category", "expense_date"]
Order = Literal["asc", "desc"]

class ExpenseIn(BaseModel):   # what the client sends
    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1)
    amount: float = Field(gt=0, allow_inf_nan=False)
    category: Category
    expense_date: date

    @field_validator("expense_date")
    @classmethod
    def not_in_future(cls, value):
        if value > date.today():
            raise ValueError("Date cannot be in the future")
        return value


class ExpenseOut(BaseModel):  # what the API returns
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    amount: float
    category: str
    expense_date: date

class UserCreate(BaseModel):
    name: str
    email: EmailStr
    password: str = Field(min_length=8)

    @field_validator("name")
    @classmethod
    def name_not_blank(cls, value):
        value = value.strip()
        if not value:
            raise ValueError("Name cannot be blank")
        return value

class UserOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    email: str


class Token(BaseModel):
    access_token: str
    token_type: str

class ExpensePage(BaseModel):
    items: list[ExpenseOut]
    total: int
    page: int
    limit: int

class BudgetIn(BaseModel):   # client anuppurathu
    category: Category
    month: str = Field(pattern=r"^\d{4}-(0[1-9]|1[0-2])$")   # YYYY-MM
    limit_amount: float = Field(gt=0, allow_inf_nan=False)

class BudgetOut(BudgetIn):   # server thiruppi anuppurathu
    model_config = ConfigDict(from_attributes=True)
    id: int

class ExpenseSaved(ExpenseOut):
    warning: str | None = None