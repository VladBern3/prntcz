"""Database engine, session factory and declarative base."""

from collections.abc import Callable, Iterator
from contextlib import AbstractContextManager
from functools import lru_cache

from sqlalchemy import Engine, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import get_settings


class Base(DeclarativeBase):
    """Base class for all ORM models (models are added from M1)."""


@lru_cache
def get_engine() -> Engine:
    return create_engine(
        get_settings().database_url.get_secret_value(),
        pool_pre_ping=True,
        # Fail fast instead of hanging requests/health checks when the DB is unreachable.
        connect_args={"connect_timeout": 3},
    )


@lru_cache
def _session_factory() -> sessionmaker[Session]:
    return sessionmaker(bind=get_engine(), expire_on_commit=False)


def get_session() -> Iterator[Session]:
    """FastAPI dependency yielding a request-scoped session."""
    with _session_factory()() as session:
        yield session


def get_session_factory() -> Callable[[], AbstractContextManager[Session]]:
    """FastAPI dependency for work that outlives the request handler (e.g. streaming responses).

    A request-scoped session cannot be used from a response generator; this returns a factory
    for fresh sessions instead. Tests override it to reuse their transactional session.
    """
    return _session_factory()
