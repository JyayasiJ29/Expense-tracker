from contextlib import asynccontextmanager

from fastapi import FastAPI

from app import models  # noqa: F401  (import registers the tables with Base)
from app.database import Base, engine
from app.routers import categories, expenses


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs once at startup: create the tables if they don't exist yet
    Base.metadata.create_all(bind=engine)
    yield


app = FastAPI(title="Expense Tracker API", version="1.0.0", lifespan=lifespan)

app.include_router(categories.router)
app.include_router(expenses.router)


@app.get("/health", tags=["health"])
def health():
    return {"status": "ok"}
