"""All database queries live here, so endpoints stay thin."""
from datetime import date
from decimal import Decimal
from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app import models, schemas


def _money(value) -> Decimal:
    """Turn a DB sum into a Decimal with exactly 2 decimal places."""
    return Decimal(str(value or 0)).quantize(Decimal("0.01"))


# ---------- Categories ----------
def get_category(db: Session, category_id: int) -> Optional[models.Category]:
    return db.get(models.Category, category_id)


def get_category_by_name(db: Session, name: str) -> Optional[models.Category]:
    return db.scalar(select(models.Category).where(models.Category.name == name))


def list_categories(db: Session) -> list[models.Category]:
    return list(db.scalars(select(models.Category).order_by(models.Category.name)))


def create_category(db: Session, data: schemas.CategoryCreate) -> models.Category:
    category = models.Category(name=data.name)
    db.add(category)
    db.commit()
    db.refresh(category)  # reload to get the generated id
    return category


# ---------- Expenses ----------
def get_expense(db: Session, expense_id: int) -> Optional[models.Expense]:
    return db.get(models.Expense, expense_id)


def list_expenses(
    db: Session,
    start_date: Optional[date] = None,
    end_date: Optional[date] = None,
    category_id: Optional[int] = None,
    skip: int = 0,
    limit: int = 50,
) -> list[models.Expense]:
    query = select(models.Expense)
    # Add a WHERE clause only for the filters the client actually sent
    if start_date:
        query = query.where(models.Expense.expense_date >= start_date)
    if end_date:
        query = query.where(models.Expense.expense_date <= end_date)
    if category_id:
        query = query.where(models.Expense.category_id == category_id)
    query = (
        query.order_by(models.Expense.expense_date.desc(), models.Expense.id.desc())
        .offset(skip)
        .limit(limit)
    )
    return list(db.scalars(query))


def create_expense(db: Session, data: schemas.ExpenseCreate) -> models.Expense:
    expense = models.Expense(**data.model_dump())
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


def update_expense(
    db: Session, expense: models.Expense, data: schemas.ExpenseUpdate
) -> models.Expense:
    # exclude_unset: only fields the client sent. Skip explicit nulls (columns are NOT NULL).
    changes = data.model_dump(exclude_unset=True)
    for field, value in changes.items():
        if value is not None:
            setattr(expense, field, value)
    db.commit()
    db.refresh(expense)
    return expense


def delete_expense(db: Session, expense: models.Expense) -> None:
    db.delete(expense)
    db.commit()


# ---------- Summary ----------
def monthly_summary(db: Session, year: int, month: int) -> schemas.MonthlySummary:
    first_day = date(year, month, 1)
    # First day of the next month (December rolls over to January of next year)
    next_month = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)

    # SELECT category name, SUM(amount), COUNT(*) ... GROUP BY category
    rows = db.execute(
        select(
            models.Category.name,
            func.sum(models.Expense.amount),
            func.count(models.Expense.id),
        )
        .join(models.Category, models.Expense.category_id == models.Category.id)
        .where(models.Expense.expense_date >= first_day)
        .where(models.Expense.expense_date < next_month)
        .group_by(models.Category.name)
        .order_by(models.Category.name)
    ).all()

    by_category = [
        schemas.CategoryTotal(category=name, total=_money(total))
        for name, total, _ in rows
    ]
    return schemas.MonthlySummary(
        year=year,
        month=month,
        total=_money(sum(item.total for item in by_category)),
        count=sum(count for _, _, count in rows),
        by_category=by_category,
    )
