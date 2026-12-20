from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

MANAIRA = "018901"
DATA_DEVOLUCAO = "2026-10-15"


def _inserir_usuario(
    session: Session,
    *,
    login: str,
    nome: str,
    perfil: str = "digitador",
) -> int:
    session.execute(
        text(
            """
            INSERT INTO usuario (login, nome, perfil)
            VALUES (:login, :nome, :perfil)
            """
        ),
        {"login": login, "nome": nome, "perfil": perfil},
    )
    session.flush()
    return session.execute(
        text("SELECT id_usuario FROM usuario WHERE login = :login"),
        {"login": login},
    ).scalar_one()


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


def test_cadastro_intervalo_manaira_retorna_201_com_55_notas(
    client: TestClient, db_session: Session
) -> None:
    _inserir_usuario(
        db_session, login="sistema", nome="Usuário do sistema", perfil="ti"
    )

    response = client.post("/api/v1/lancamentos", json=_payload())

    assert response.status_code == 201
    body = response.json()
    assert body["nota_inicial"] == 1628
    assert body["nota_final"] == 1682
    assert body["qtd_notas"] == 55
    assert Decimal(str(body["valor_total"])) == Decimal("125837.40")


def test_valor_brasileiro_e_gravado_como_decimal(
    client: TestClient, db_session: Session
) -> None:
    _inserir_usuario(
        db_session, login="sistema", nome="Usuário do sistema", perfil="ti"
    )

    response = client.post(
        "/api/v1/lancamentos",
        json=_payload(nota_inicial=10, nota_final=12, valor_total="1.234,56"),
    )

    assert response.status_code == 201
    gravado = db_session.execute(
        text("SELECT valor_total FROM lancamento WHERE id_lancamento = :id"),
        {"id": response.json()["id_lancamento"]},
    ).scalar_one()
    assert gravado == Decimal("1234.56")


def test_nota_final_menor_retorna_422_no_campo_nota_final(
    client: TestClient, db_session: Session
) -> None:
    _inserir_usuario(
        db_session, login="sistema", nome="Usuário do sistema", perfil="ti"
    )

    response = client.post(
        "/api/v1/lancamentos",
        json=_payload(nota_inicial=900, nota_final=855),
    )

    assert response.status_code == 422
    detalhe = response.json()["detail"]
    assert any(
        item["campo"] == "nota_final"
        and item["mensagem"]
        == "A nota final precisa ser igual ou maior que a nota inicial."
        for item in detalhe
    )


def test_valor_zero_retorna_422(client: TestClient, db_session: Session) -> None:
    _inserir_usuario(
        db_session, login="sistema", nome="Usuário do sistema", perfil="ti"
    )

    response = client.post("/api/v1/lancamentos", json=_payload(valor_total=0))

    assert response.status_code == 422
    detalhe = response.json()["detail"]
    assert any(item["campo"] == "valor_total" for item in detalhe)


def test_loja_inativa_retorna_422(client: TestClient, db_session: Session) -> None:
    _inserir_usuario(
        db_session, login="sistema", nome="Usuário do sistema", perfil="ti"
    )
    db_session.execute(
        text("UPDATE filial SET ativa = FALSE WHERE codigo = :codigo"),
        {"codigo": MANAIRA},
    )
    db_session.flush()

    response = client.post("/api/v1/lancamentos", json=_payload())

    assert response.status_code == 422
    assert response.json() == {"detail": "A loja está inativa."}


def test_id_usuario_cadastro_vem_do_cabecalho_x_usuario(
    client: TestClient, db_session: Session
) -> None:
    _inserir_usuario(
        db_session, login="sistema", nome="Usuário do sistema", perfil="ti"
    )
    id_maria = _inserir_usuario(db_session, login="maria", nome="Maria Silva")

    response = client.post(
        "/api/v1/lancamentos",
        json=_payload(),
        headers={"X-Usuario": "maria"},
    )

    assert response.status_code == 201
    assert response.json()["id_usuario_cadastro"] == id_maria
