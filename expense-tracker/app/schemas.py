from datetime import date, datetime
from decimal import Decimal
from typing import Annotated, Optional

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StringConstraints

# Reusable type: text with spaces trimmed, 1 to N characters
Name = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
Title = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
# Money: positive, at most 10 digits in total, at most 2 after the decimal point
Money = Annotated[Decimal, Field(gt=0, max_digits=10, decimal_places=2)]


# ---------- Categories ----------
class CategoryCreate(BaseModel):
    name: Name


class CategoryOut(BaseModel):
    # from_attributes lets Pydantic read data from a SQLAlchemy object
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


# ---------- Expenses ----------
def _not_in_future(value: date) -> date:
    if value > date.today():
        raise ValueError("expense_date cannot be in the future")
    return value


# A date that is run through our check after Pydantic parses it
PastOrTodayDate = Annotated[date, AfterValidator(_not_in_future)]


class ExpenseCreate(BaseModel):
    title: Title
    amount: Money
    expense_date: PastOrTodayDate
    category_id: int


class ExpenseUpdate(BaseModel):
    """Every field is optional, so the client can send only what changed (PATCH)."""

    title: Optional[Title] = None
    amount: Optional[Money] = None
    expense_date: Optional[PastOrTodayDate] = None
    category_id: Optional[int] = None


class ExpenseOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    amount: Decimal
    expense_date: date
    category_id: int
    created_at: datetime


# ---------- Summary ----------
class CategoryTotal(BaseModel):
    category: str
    total: Decimal


class MonthlySummary(BaseModel):
    year: int
    month: int
    total: Decimal
    count: int
    by_category: list[CategoryTotal]
