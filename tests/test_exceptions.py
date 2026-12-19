from fastapi.testclient import TestClient

from app.main import create_app
from app.shared.exceptions import BusinessRuleError, ConflictError, NotFoundError


def _client_raising(error: Exception) -> TestClient:
    application = create_app()

    @application.get("/_erro")
    def _erro():
        raise error

    return TestClient(application)


def test_not_found():
    with _client_raising(NotFoundError("Loja não encontrada")) as client:
        response = client.get("/_erro")

    assert response.status_code == 404
    assert response.json() == {"detail": "Loja não encontrada"}


def test_conflict():
    with _client_raising(ConflictError("Lançamento já existe")) as client:
        response = client.get("/_erro")

    assert response.status_code == 409
    assert response.json() == {"detail": "Lançamento já existe"}


def test_business_rule():
    with _client_raising(BusinessRuleError("Devolução fora do prazo")) as client:
        response = client.get("/_erro")

    assert response.status_code == 422
    assert response.json() == {"detail": "Devolução fora do prazo"}
