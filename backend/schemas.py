from datetime import date
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

Category = Literal["Food", "Travel", "Bills", "Other"]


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
