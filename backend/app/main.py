"""FastAPI application entry point."""

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import health
from app.core.config import get_settings
from app.core.request_id import RequestIdMiddleware


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="PRNT.CZ API",
        version=settings.app_version,
        # Hide interactive docs in production; OpenAPI stays available to the team via CI artifacts.
        docs_url=None if settings.env == "production" else "/docs",
        redoc_url=None,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["GET", "POST", "PATCH", "DELETE"],
        allow_headers=["Content-Type", "X-Request-ID"],
        expose_headers=["X-Request-ID"],
    )
    app.add_middleware(RequestIdMiddleware)

    app.include_router(health.router)

    api_v1 = APIRouter(prefix="/api/v1")
    # Domain routers (catalog, designs, feedback, chat) are added from M1.
    app.include_router(api_v1)
    return app


app = create_app()
