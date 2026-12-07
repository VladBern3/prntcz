"""Test fixtures.

Tests run against a real Postgres (`docker compose up -d postgres qdrant`), in a dedicated
`<db>_test` database built with Alembic migrations. Each test runs inside a transaction that
is rolled back, so tests are isolated and leave no data behind.
"""

import os
import tempfile

from sqlalchemy.engine import make_url

_base = make_url(
    os.environ.get("DATABASE_URL", "postgresql+psycopg://prnt:prnt@127.0.0.1:5432/prnt")
)
TEST_DB_URL = _base.set(database=f"{_base.database}_test")
os.environ["DATABASE_URL"] = TEST_DB_URL.render_as_string(hide_password=False)
os.environ["ENV"] = "test"
# Never use the developer's real credentials from .env in tests (env vars beat .env files):
# no traces to Langfuse, no Claude calls, no embedding-model downloads.
for _key in ("ANTHROPIC_API_KEY", "LANGFUSE_PUBLIC_KEY", "LANGFUSE_SECRET_KEY", "SUPPORT_PHONE"):
    os.environ[_key] = ""
os.environ["LLM_PROVIDER"] = "fake"
os.environ["EMBED_MODEL"] = "hash-bow-256"
os.environ["RAG_COLLECTION"] = "prnt_knowledge_test"
os.environ["STORAGE_DIR"] = tempfile.mkdtemp(prefix="prnt-uploads-")

import io  # noqa: E402
from collections.abc import Callable, Iterator  # noqa: E402

import pytest  # noqa: E402
from alembic import command  # noqa: E402
from alembic.config import Config  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from PIL import Image  # noqa: E402
from sqlalchemy import create_engine, text  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402

from app.core.security import hash_password  # noqa: E402
from app.db import get_engine, get_session  # noqa: E402
from app.main import create_app  # noqa: E402
from app.models import Role, User  # noqa: E402
from app.seed import seed_catalog  # noqa: E402


@pytest.fixture(scope="session")
def migrated_db() -> None:
    admin = create_engine(_base.set(database="postgres"), isolation_level="AUTOCOMMIT")
    with admin.connect() as conn:
        conn.execute(text(f'DROP DATABASE IF EXISTS "{TEST_DB_URL.database}" WITH (FORCE)'))
        conn.execute(text(f'CREATE DATABASE "{TEST_DB_URL.database}"'))
    admin.dispose()
    command.upgrade(Config("alembic.ini"), "head")
    with Session(get_engine()) as db:
        seed_catalog(db)
        db.commit()


@pytest.fixture
def db(migrated_db) -> Iterator[Session]:
    conn = get_engine().connect()
    outer = conn.begin()
    session = Session(bind=conn, join_transaction_mode="create_savepoint", expire_on_commit=False)
    try:
        yield session
    finally:
        session.close()
        outer.rollback()
        conn.close()


@pytest.fixture
def app(db):
    application = create_app()
    application.dependency_overrides[get_session] = lambda: db
    return application


@pytest.fixture
def new_client(app) -> Callable[[], TestClient]:
    """Each call returns an independent browser (own cookie jar = own session)."""

    def _make() -> TestClient:
        return TestClient(app)

    return _make


@pytest.fixture
def guest(new_client) -> TestClient:
    c = new_client()
    assert c.post("/api/v1/auth/guest").status_code == 200
    return c


@pytest.fixture
def admin(db, new_client) -> TestClient:
    db.add(
        User(
            email="admin@example.com",
            password_hash=hash_password("admin-pass-123"),
            role=Role.ADMIN,
        )
    )
    db.flush()
    c = new_client()
    r = c.post(
        "/api/v1/auth/login", json={"email": "admin@example.com", "password": "admin-pass-123"}
    )
    assert r.status_code == 200, r.text
    return c


def png_bytes(size=(200, 100), mode="RGBA", fmt="PNG") -> bytes:
    buf = io.BytesIO()
    Image.new(mode, size, (255, 0, 0, 255) if mode == "RGBA" else 0).save(buf, format=fmt)
    return buf.getvalue()


@pytest.fixture
def upload(guest) -> Callable[..., dict]:
    def _upload(
        client: TestClient = guest, data: bytes | None = None, name: str = "logo.png"
    ) -> dict:
        r = client.post("/api/v1/assets", files={"file": (name, data or png_bytes(), "image/png")})
        assert r.status_code == 201, r.text
        return r.json()

    return _upload
