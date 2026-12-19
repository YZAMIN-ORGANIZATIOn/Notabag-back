def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_openapi_title(client):
    response = client.get("/openapi.json")

    assert response.status_code == 200
    assert response.json()["info"]["title"] == "Sistema de Controle de Devoluções"


def test_docs(client):
    response = client.get("/docs")

    assert response.status_code == 200
    assert "Sistema de Controle de Devoluções" in response.text
