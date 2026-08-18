"""FastAPI application entry point.

Run with: uvicorn backend.app.api.main:app --reload
"""

from __future__ import annotations

import sys

# Windows-only import-order workaround (see backend/tests/conftest.py for the
# full explanation): this process imports both the ML subsystem (pandas,
# via backend.app.ml.data_generator) and the RAG subsystem (torch, via
# sentence-transformers) in one process. `import pandas` before `import
# torch` breaks torch's native DLL init on this setup -- importing torch
# first, before any other module in this process gets a chance to import
# pandas, avoids it. No-op on non-Windows platforms.
if sys.platform == "win32":
    try:
        import torch  # noqa: F401
    except ImportError:
        pass

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.api.routers import alerts, cases, copilot, inference, investigations
from backend.app.core.config import get_settings
from backend.app.core.logging_config import configure_logging
from backend.app.db.session import init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


def create_app() -> FastAPI:
    settings = get_settings()
    configure_logging(settings.log_level)

    app = FastAPI(title=settings.app_name, version="0.1.0", lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=[
            "http://localhost:5173",
            "http://localhost:5174",
            "http://127.0.0.1:5173",
            "http://127.0.0.1:5174",
            "http://localhost:3000",
        ],
        allow_origin_regex=r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$",
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(inference.router)
    app.include_router(cases.router)
    app.include_router(copilot.router)
    app.include_router(alerts.router)
    app.include_router(investigations.router)

    @app.get("/health", tags=["meta"])
    def health() -> dict:
        return {"status": "ok"}

    return app


app = create_app()
