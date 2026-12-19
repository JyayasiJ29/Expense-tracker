import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

load_dotenv()  # reads the .env file into environment variables

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg2://postgres:postgres@localhost:5432/expense_tracker",
)

# The engine manages the connection pool to PostgreSQL.
# It connects lazily, i.e. only when the first query runs.
engine = create_engine(DATABASE_URL)

# A session is one "conversation" with the database (one per request).
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False)


class Base(DeclarativeBase):
    """All models inherit from this, so SQLAlchemy can find the tables."""


def get_db():
    """FastAPI dependency: open a session, hand it to the endpoint, always close it."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
