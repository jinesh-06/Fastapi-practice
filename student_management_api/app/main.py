"""FastAPI application setup."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI
from sqlalchemy.engine import Engine

from app.database import Base, engine
from app.routers import messages, students


def create_app(database_engine: Engine = engine) -> FastAPI:
    """Create the API and initialize tables for the provided database."""

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        Base.metadata.create_all(bind=database_engine)
        yield

    app = FastAPI(
        title="Student Management API",
        description="A beginner-friendly API for students and chat messages.",
        version="1.0.0",
        lifespan=lifespan,
    )
    app.include_router(students.router)
    app.include_router(messages.router)

    @app.get("/health", tags=["health"])
    def health_check() -> dict[str, str]:
        """Report that the API process is running."""
        return {"status": "healthy"}

    return app


app = create_app()
