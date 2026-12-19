import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app import models  # noqa: F401
from app.database import Base, get_db
from app.main import app


@pytest.fixture
def client():
    # Tests use a throwaway in-memory SQLite DB, never your real PostgreSQL one.
    # StaticPool keeps one shared connection so the in-memory DB survives across sessions.
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)

    def override_get_db():
        db = TestingSession()
        try:
            yield db
        finally:
            db.close()

    # Swap the real DB dependency for the test one
    app.dependency_overrides[get_db] = override_get_db
    # No "with": we skip the startup event, which would touch PostgreSQL
    yield TestClient(app)
    app.dependency_overrides.clear()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def food(client):
    """A ready-made 'Food' category."""
    return client.post("/categories", json={"name": "Food"}).json()


@pytest.fixture
def travel(client):
    return client.post("/categories", json={"name": "Travel"}).json()


def make_expense(client, category_id, **overrides):
    """Helper: create an expense with sensible defaults."""
    payload = {
        "title": "Lunch",
        "amount": "10.50",
        "expense_date": "2026-11-05",
        "category_id": category_id,
    }
    payload.update(overrides)
    return client.post("/expenses", json=payload)
