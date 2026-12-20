import os
import time
from collections.abc import Generator
from pathlib import Path

from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import Session


def _load_env_test() -> None:
    env_path = Path(__file__).resolve().parents[1] / ".env.test"
    if not env_path.exists():
        os.environ.setdefault("PROJECT_NAME", "Sistema de Controle de Devoluções")
        os.environ.setdefault("API_PREFIX", "/api/v1")
        os.environ.setdefault(
            "DATABASE_URL",
            "postgresql+psycopg://devolucoes:devolucoes@localhost:5433/devolucoes_test",
        )
        return

    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        os.environ.setdefault(key.strip(), value.strip())


_load_env_test()

import pytest
from app.core.config import get_settings
from app.db.session import get_db
from app.main import create_app
from fastapi.testclient import TestClient

get_settings.cache_clear()


def _wait_for_postgres(database_url: str, attempts: int = 30) -> None:
    engine = create_engine(database_url, pool_pre_ping=True)
    last_error: Exception | None = None
    try:
        for _ in range(attempts):
            try:
                with engine.connect() as connection:
                    connection.execute(text("SELECT 1"))
                return
            except OperationalError as exc:
                last_error = exc
                time.sleep(1)
    finally:
        engine.dispose()

    raise RuntimeError(
        "PostgreSQL de teste indisponível em "
        f"{database_url}. Suba o banco com: "
        "docker compose -f docker-compose.test.yml up -d"
    ) from last_error


@pytest.fixture(scope="session", autouse=True)
def apply_migrations() -> None:
    settings = get_settings()
    database_url = settings.sqlalchemy_database_url
    if "sqlite" in database_url:
        raise RuntimeError("Os testes precisam rodar contra PostgreSQL, não SQLite.")

    _wait_for_postgres(database_url)
    command.upgrade(Config("alembic.ini"), "head")


@pytest.fixture(scope="session")
def db_engine() -> Generator[Engine, None, None]:
    engine = create_engine(
        get_settings().sqlalchemy_database_url,
        pool_pre_ping=True,
    )
    yield engine
    engine.dispose()


@pytest.fixture
def db_session(db_engine: Engine) -> Generator[Session, None, None]:
    connection = db_engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, join_transaction_mode="create_savepoint")
    try:
        yield session
    finally:
        session.close()
        transaction.rollback()
        connection.close()


@pytest.fixture
def client(db_session: Session) -> Generator[TestClient, None, None]:
    application = create_app()

    def override_get_db() -> Generator[Session, None, None]:
        yield db_session

    application.dependency_overrides[get_db] = override_get_db
    with TestClient(application) as test_client:
        yield test_client
    application.dependency_overrides.clear()
