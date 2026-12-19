# Expense Tracker API

A REST API to record expenses, filter them by date and category, and get a monthly summary.

**Stack:** Python, FastAPI, PostgreSQL, SQLAlchemy 2.0, Pydantic v2, Pytest.

## Features

- Add, view, update (partial) and delete expenses
- Categories, with unique names
- Filter expenses by date range and category, with pagination
- Monthly summary: total, count and per-category totals
- Input validation and clear error responses
- Automated tests (isolated in-memory database)

## Project structure

```
app/
├── main.py          # app creation, startup, routers
├── database.py      # engine, session, get_db dependency
├── models.py        # SQLAlchemy tables
├── schemas.py       # Pydantic request/response models
├── crud.py          # all database queries
└── routers/         # endpoints (categories, expenses)
tests/               # pytest tests
```

Layers: **router** (HTTP) → **crud** (queries) → **models** (tables). Schemas validate data entering and leaving the API.

## Database

| categories | | expenses | |
|---|---|---|---|
| id (PK) | | id (PK) | |
| name (unique) | | title | |
| | | amount `NUMERIC(10,2)` | |
| | | expense_date (indexed) | |
| | | created_at | |
| | | category_id (FK → categories.id) | |

## Run locally

Requires Python 3.10 or newer (tested versions of the libraries support up to 3.14).

1. Start PostgreSQL (Docker is easiest):
   ```bash
   docker compose up -d
   ```
2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv venv
   source venv/bin/activate        # Windows: venv\Scripts\activate
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
3. Create your env file (adjust it if your database settings differ):
   ```bash
   cp .env.example .env
   ```
4. Start the server (tables are created automatically on startup):
   ```bash
   uvicorn app.main:app --reload
   ```
5. Open the interactive docs at http://127.0.0.1:8000/docs

## Endpoints

| Method | Path | Description | Success |
|---|---|---|---|
| POST | `/categories` | Create a category | 201 |
| GET | `/categories` | List categories | 200 |
| POST | `/expenses` | Create an expense | 201 |
| GET | `/expenses` | List expenses (filters below) | 200 |
| GET | `/expenses/{id}` | Get one expense | 200 |
| PATCH | `/expenses/{id}` | Update some fields | 200 |
| DELETE | `/expenses/{id}` | Delete an expense | 204 |
| GET | `/expenses/summary?year=&month=` | Monthly summary | 200 |
| GET | `/health` | Health check | 200 |

**Filters for `GET /expenses`:** `start_date`, `end_date`, `category_id`, `skip` (default 0), `limit` (default 50, max 100).

### Example

```bash
curl -X POST localhost:8000/categories -H "Content-Type: application/json" \
  -d '{"name": "Food"}'

curl -X POST localhost:8000/expenses -H "Content-Type: application/json" \
  -d '{"title": "Lunch", "amount": "10.50", "expense_date": "2026-11-05", "category_id": 1}'

curl "localhost:8000/expenses?start_date=2026-11-01&end_date=2026-11-30&category_id=1"

curl "localhost:8000/expenses/summary?year=2026&month=11"
```

Summary response:

```json
{
  "year": 2026,
  "month": 11,
  "total": "35.00",
  "count": 3,
  "by_category": [
    {"category": "Food", "total": "15.00"},
    {"category": "Travel", "total": "20.00"}
  ]
}
```

## Error responses

| Code | When |
|---|---|
| 400 | `start_date` is after `end_date` |
| 404 | Expense or category not found |
| 409 | Category name already exists |
| 422 | Invalid input (negative amount, more than 2 decimals, future date, empty title, bad month, ...) |

## Tests

```bash
pytest
```

Tests run against an in-memory SQLite database by overriding the `get_db` dependency, so they never touch your PostgreSQL data.

## Design decisions

- **`Numeric(10,2)` / `Decimal` for money**, never float, to avoid rounding errors.
- **PATCH with optional fields** so clients send only what changed.
- **Summary route declared before `/{expense_id}`** so `summary` is not parsed as an id.
- **Pagination** (`skip`/`limit`, capped at 100) so one request cannot return unlimited rows.
- **Date range uses `>= first day` and `< first day of next month`**, which handles month lengths and leap years safely.

## Possible improvements

- Alembic migrations instead of `create_all`
- JWT authentication with per-user expenses
- Dockerfile for the API itself and a CI workflow running `pytest`
