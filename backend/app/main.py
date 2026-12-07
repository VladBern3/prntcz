"""FastAPI application entry point."""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import APIRouter, FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.ai import observability
from app.ai.rag import warmup
from app.api import (
    assets,
    auth,
    catalog,
    chat,
    designs,
    feedback,
    health,
    knowledge,
    ops,
    orders,
    quotes,
    users,
)
from app.core.config import get_settings
from app.core.csrf import OriginCheckMiddleware
from app.core.request_id import RequestIdMiddleware
from app.services import retention


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    s = get_settings()
    if s.env != "test":
        # Model load + knowledge sync in the background: the API is up at once (ADR 0009).
        warmup.start(sync_knowledge=s.knowledge_sync_on_start)
        retention.start_scheduler()  # daily purge of expired data
    yield
    observability.shutdown()  # flush pending traces


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(
        title="PRNT.CZ API",
        version=settings.app_version,
        # Hide interactive docs in production; OpenAPI stays available to the team via CI artifacts.
        docs_url=None if settings.env == "production" else "/docs",
        redoc_url=None,
        lifespan=lifespan,
    )

    # Middleware added later wraps earlier ones: RequestId -> CORS -> Origin check -> routes.
    app.add_middleware(OriginCheckMiddleware, allowed_origins=settings.cors_origins)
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
    for module in (auth, catalog, assets, designs, feedback, quotes, orders, chat):
        api_v1.include_router(module.router)
    api_v1.include_router(catalog.admin_router)
    api_v1.include_router(ops.router)
    api_v1.include_router(knowledge.router)
    api_v1.include_router(users.router)
    api_v1.include_router(orders.admin_router)
    app.include_router(api_v1)
    return app


app = create_app()
