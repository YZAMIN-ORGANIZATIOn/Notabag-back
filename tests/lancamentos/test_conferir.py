from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

MANAIRA = "018901"
DATA_DEVOLUCAO = "2026-10-15"
FRASE_MANAIRA = (
    "loja 359.S. MANAIRA SHOP - PB: notas 1628 a 1682 (55 notas), valor R$ 125.837,40"
)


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


def _contar(session: Session, tabela: str) -> int:
    return session.execute(text(f"SELECT COUNT(*) FROM {tabela}")).scalar_one()


def test_conferir_dados_validos_retorna_frase_e_qtd_notas(
    client: TestClient,
) -> None:
    response = client.post("/api/v1/lancamentos/conferir", json=_payload())

    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is True
    assert body["qtd_notas"] == 55
    assert body["frase"] == FRASE_MANAIRA
    assert "R$ 125.837,40" in body["frase"]
    assert body["erros"] == {}


def test_conferir_dados_com_erro_retorna_ok_false_e_erros_por_campo(
    client: TestClient,
) -> None:
    response = client.post(
        "/api/v1/lancamentos/conferir",
        json=_payload(nota_inicial=900, nota_final=855),
    )

    assert response.status_code == 200
    body = response.json()
    assert body["ok"] is False
    assert body["erros"]["nota_final"] == (
        "A nota final precisa ser igual ou maior que a nota inicial."
    )


def test_conferir_nao_grava_lancamento_nem_alteracao(
    client: TestClient, db_session: Session
) -> None:
    lancamentos_antes = _contar(db_session, "lancamento")
    alteracoes_antes = _contar(db_session, "alteracao")

    response = client.post("/api/v1/lancamentos/conferir", json=_payload())

    assert response.status_code == 200
    assert response.json()["ok"] is True
    assert _contar(db_session, "lancamento") == lancamentos_antes
    assert _contar(db_session, "alteracao") == alteracoes_antes
