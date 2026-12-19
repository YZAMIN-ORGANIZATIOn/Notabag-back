import os

os.environ["PROJECT_NAME"] = "Sistema de Controle de Devoluções"
os.environ["API_PREFIX"] = "/api/v1"
os.environ["DATABASE_URL"] = (
    "postgresql+psycopg://devolucoes:devolucoes@localhost:5432/devolucoes"
)

import pytest
from fastapi.testclient import TestClient

from app.core.config import get_settings

get_settings.cache_clear()

from app.main import create_app


@pytest.fixture
def client():
    application = create_app()
    with TestClient(application) as test_client:
        yield test_client
