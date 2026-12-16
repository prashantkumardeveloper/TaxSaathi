"""TaxSaathi FastAPI Application Entrypoint."""

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import ais, auth, documents, health, profile, tax
from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine
from app.services.demo_data import ensure_demo_seed


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        ensure_demo_seed(db)
    finally:
        db.close()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="TaxSaathi API",
        description="Smart Tax Planning for Every Salaried Indian — Deterministic Tax Engine & Document Extraction API",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router, prefix="/api/v1")
    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(documents.router, prefix="/api/v1")
    app.include_router(tax.router, prefix="/api/v1")
    app.include_router(ais.router, prefix="/api/v1")
    app.include_router(profile.deadlines_router, prefix="/api/v1")
    app.include_router(profile.reports_router, prefix="/api/v1")
    app.include_router(profile.profile_router, prefix="/api/v1")

    return app


app = create_app()
