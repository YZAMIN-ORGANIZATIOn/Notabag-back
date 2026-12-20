from fastapi.testclient import TestClient

LOJAS_CARGA = {
    "345.S. RIOMAR RECIFE",
    "352.S. MIDWAY - RN",
    "359.S. MANAIRA SHOP - PB",
    "373.S. MANGABEIRA - PB",
    "375.S. NATAL - RN",
    "388.S. RECIFE - PE",
    "403.S. PATTEO OLINDA - PE",
}


def test_get_ativas_retorna_as_7_lojas_da_carga(client: TestClient) -> None:
    response = client.get("/api/v1/lojas", params={"ativas": True})

    assert response.status_code == 200
    lojas = response.json()
    nomes = [loja["nome"] for loja in lojas]
    assert len(lojas) == 7
    assert set(nomes) == LOJAS_CARGA
    assert nomes == sorted(nomes)
    assert all(loja["ativa"] is True for loja in lojas)
    assert all(loja["filial"] == loja["id"] for loja in lojas)


def test_loja_desativada_some_da_lista_mas_continua_no_get_por_id(
    client: TestClient,
) -> None:
    lista = client.get("/api/v1/lojas", params={"ativas": True}).json()
    loja = lista[0]

    patch = client.patch(f"/api/v1/lojas/{loja['id']}", json={"ativa": False})
    assert patch.status_code == 200
    assert patch.json()["ativa"] is False

    ativas = client.get("/api/v1/lojas", params={"ativas": True}).json()
    assert loja["id"] not in {item["id"] for item in ativas}

    detalhe = client.get(f"/api/v1/lojas/{loja['id']}")
    assert detalhe.status_code == 200
    assert detalhe.json()["id"] == loja["id"]
    assert detalhe.json()["ativa"] is False


def test_filial_curta_retorna_422(client: TestClient) -> None:
    response = client.post(
        "/api/v1/lojas",
        json={"nome": "Loja teste curta", "filial": "18901"},
    )

    assert response.status_code == 422


def test_filial_com_hifen_retorna_422(client: TestClient) -> None:
    response = client.post(
        "/api/v1/lojas",
        json={"nome": "Loja teste hifen", "filial": "0189-01"},
    )

    assert response.status_code == 422


def test_nome_duplicado_retorna_409(client: TestClient) -> None:
    response = client.post(
        "/api/v1/lojas",
        json={"nome": "359.S. MANAIRA SHOP - PB", "filial": "01ZZ99"},
    )

    assert response.status_code == 409
    assert response.json() == {"detail": "Já existe uma loja com esse nome"}


def test_nao_existe_endpoint_delete(client: TestClient) -> None:
    response = client.delete("/api/v1/lojas/018901")

    assert response.status_code == 405


def test_post_converte_filial_para_maiusculas(client: TestClient) -> None:
    response = client.post(
        "/api/v1/lojas",
        json={"nome": "Loja Nova Teste", "filial": "01ab99"},
    )

    assert response.status_code == 201
    assert response.json()["filial"] == "01AB99"
    assert response.json()["id"] == "01AB99"
