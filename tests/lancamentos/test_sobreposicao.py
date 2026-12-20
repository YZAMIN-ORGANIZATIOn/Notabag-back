from app.modules.lancamentos.repository import LancamentoRepository
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

MANAIRA = "018901"
MANGABEIRA = "01A301"
DATA_DEVOLUCAO = "2026-10-15"
MENSAGEM_SOBREPOSTO = (
    "As notas 1680 a 1700 já foram lançadas para esta loja "
    "em 15/10/2026 (notas 1628 a 1682)."
)


def _inserir_usuario(session: Session) -> None:
    session.execute(
        text(
            """
            INSERT INTO usuario (login, nome, perfil)
            VALUES ('sistema', 'Usuário do sistema', 'ti')
            """
        )
    )
    session.flush()


def _payload(**overrides) -> dict:
    dados = {
        "id_loja": MANAIRA,
        "filial": MANAIRA,
        "data_devolucao": DATA_DEVOLUCAO,
        "nota_inicial": 1628,
        "nota_final": 1682,
        "valor_total": "R$ 125.837,40",
    }
    dados.update(overrides)
    return dados


def _criar(client: TestClient, **overrides) -> dict:
    response = client.post("/api/v1/lancamentos", json=_payload(**overrides))
    assert response.status_code == 201
    return response.json()


def test_intervalo_sobreposto_na_manaira_retorna_409(
    client: TestClient, db_session: Session
) -> None:
    _inserir_usuario(db_session)
    _criar(client)

    response = client.post(
        "/api/v1/lancamentos",
        json=_payload(nota_inicial=1680, nota_final=1700, valor_total="100,00"),
    )

    assert response.status_code == 409
    assert response.json() == {"detail": MENSAGEM_SOBREPOSTO}


def test_mesmo_intervalo_em_outra_loja_e_aceito(
    client: TestClient, db_session: Session
) -> None:
    _inserir_usuario(db_session)
    _criar(client)

    response = client.post(
        "/api/v1/lancamentos",
        json=_payload(id_loja=MANGABEIRA, filial=MANGABEIRA),
    )

    assert response.status_code == 201
    assert response.json()["filial"] == MANGABEIRA


def test_intervalo_de_lancamento_excluido_e_aceito(
    client: TestClient, db_session: Session
) -> None:
    _inserir_usuario(db_session)
    criado = _criar(client)
    db_session.execute(
        text("UPDATE lancamento SET excluido = TRUE WHERE id_lancamento = :id"),
        {"id": criado["id_lancamento"]},
    )
    db_session.flush()

    response = client.post("/api/v1/lancamentos", json=_payload())

    assert response.status_code == 201
    assert response.json()["nota_inicial"] == 1628
    assert response.json()["nota_final"] == 1682


def test_intervalo_encostado_e_aceito(client: TestClient, db_session: Session) -> None:
    _inserir_usuario(db_session)
    _criar(client)

    response = client.post(
        "/api/v1/lancamentos",
        json=_payload(nota_inicial=1683, nota_final=1700, valor_total="100,00"),
    )

    assert response.status_code == 201
    assert response.json()["nota_inicial"] == 1683
    assert response.json()["qtd_notas"] == 18


def test_integrity_error_do_banco_vira_409(
    client: TestClient, db_session: Session, monkeypatch
) -> None:
    _inserir_usuario(db_session)
    _criar(client)

    monkeypatch.setattr(
        LancamentoRepository,
        "buscar_sobreposto",
        lambda *args, **kwargs: None,
    )

    response = client.post(
        "/api/v1/lancamentos",
        json=_payload(nota_inicial=1680, nota_final=1700, valor_total="100,00"),
    )

    assert response.status_code == 409
    assert response.status_code != 500
    assert "já foram lançadas" in response.json()["detail"]
