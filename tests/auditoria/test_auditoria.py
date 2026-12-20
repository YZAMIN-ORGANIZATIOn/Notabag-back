from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

MANAIRA = "018901"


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


def test_get_alteracoes_lista_acao_data_usuario_e_campos(
    client: TestClient, db_session: Session
) -> None:
    _inserir_usuario(db_session)
    criado = client.post(
        "/api/v1/lancamentos",
        json={
            "id_loja": MANAIRA,
            "filial": MANAIRA,
            "data_devolucao": "2026-10-15",
            "nota_inicial": 1628,
            "nota_final": 1682,
            "valor_total": "R$ 125.837,40",
        },
    )
    assert criado.status_code == 201
    id_lancamento = criado.json()["id_lancamento"]

    patch = client.patch(
        f"/api/v1/lancamentos/{id_lancamento}",
        json={
            "id_loja": MANAIRA,
            "filial": MANAIRA,
            "data_devolucao": "2026-10-15",
            "nota_inicial": 1628,
            "nota_final": 1682,
            "valor_total": "200,00",
        },
    )
    assert patch.status_code == 200

    response = client.get(f"/api/v1/lancamentos/{id_lancamento}/alteracoes")
    assert response.status_code == 200
    alteracoes = response.json()
    assert len(alteracoes) == 2
    assert alteracoes[0]["acao"] == "cadastro"
    assert alteracoes[0]["nome_usuario"] == "Usuário do sistema"
    assert alteracoes[0]["data_hora"]
    assert alteracoes[1]["acao"] == "edicao"
    assert alteracoes[1]["campos"] == [
        {
            "campo": "valor_total",
            "valor_anterior": "125837.40",
            "valor_novo": "200.00",
        }
    ]

    tamanhos = db_session.execute(
        text(
            """
            SELECT valor_anterior, valor_novo
            FROM alteracao_campo
            """
        )
    ).all()
    for anterior, novo in tamanhos:
        if anterior is not None:
            assert len(anterior) <= 60
        if novo is not None:
            assert len(novo) <= 60
