import time
from decimal import Decimal

from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

MANAIRA = "018901"
MANGABEIRA = "01A301"
LOJAS = [
    "018901",
    "01A301",
    "01B801",
    "018101",
    "01A501",
    "017601",
    "01D201",
]


def _inserir_usuario(session: Session) -> int:
    session.execute(
        text(
            """
            INSERT INTO usuario (login, nome, perfil)
            VALUES ('sistema', 'Usuário do sistema', 'ti')
            """
        )
    )
    session.flush()
    return session.execute(
        text("SELECT id_usuario FROM usuario WHERE login = 'sistema'")
    ).scalar_one()


def _inserir_lancamento(
    session: Session,
    *,
    id_usuario: int,
    filial: str,
    data: str,
    nota_inicial: int,
    nota_final: int,
    valor: str,
    excluido: bool = False,
) -> None:
    session.execute(
        text(
            """
            INSERT INTO lancamento (
                codigo_filial,
                data_devolucao,
                nota_inicial,
                nota_final,
                valor_total,
                id_usuario_cadastro,
                excluido
            )
            VALUES (
                :filial,
                CAST(:data AS DATE),
                :nota_inicial,
                :nota_final,
                CAST(:valor AS NUMERIC),
                :id_usuario,
                :excluido
            )
            """
        ),
        {
            "filial": filial,
            "data": data,
            "nota_inicial": nota_inicial,
            "nota_final": nota_final,
            "valor": valor,
            "id_usuario": id_usuario,
            "excluido": excluido,
        },
    )
    session.flush()


def test_filtros_mes_ano_loja_combinados(
    client: TestClient, db_session: Session
) -> None:
    id_usuario = _inserir_usuario(db_session)
    _inserir_lancamento(
        db_session,
        id_usuario=id_usuario,
        filial=MANAIRA,
        data="2026-10-15",
        nota_inicial=1628,
        nota_final=1682,
        valor="125837.40",
    )
    _inserir_lancamento(
        db_session,
        id_usuario=id_usuario,
        filial=MANAIRA,
        data="2026-11-02",
        nota_inicial=1700,
        nota_final=1710,
        valor="10.00",
    )
    _inserir_lancamento(
        db_session,
        id_usuario=id_usuario,
        filial=MANGABEIRA,
        data="2026-10-20",
        nota_inicial=1628,
        nota_final=1682,
        valor="50.00",
    )

    response = client.get(
        "/api/v1/historico",
        params={"mes": 10, "ano": 2026, "id_loja": MANAIRA},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["total_lancamentos"] == 1
    assert len(body["itens"]) == 1
    assert body["itens"][0]["filial"] == MANAIRA
    assert body["itens"][0]["nota_inicial"] == 1628


def test_totais_iguais_a_soma_manual_do_filtro(
    client: TestClient, db_session: Session
) -> None:
    id_usuario = _inserir_usuario(db_session)
    _inserir_lancamento(
        db_session,
        id_usuario=id_usuario,
        filial=MANAIRA,
        data="2026-10-15",
        nota_inicial=1,
        nota_final=10,
        valor="100.00",
    )
    _inserir_lancamento(
        db_session,
        id_usuario=id_usuario,
        filial=MANAIRA,
        data="2026-10-16",
        nota_inicial=11,
        nota_final=15,
        valor="50.50",
    )
    _inserir_lancamento(
        db_session,
        id_usuario=id_usuario,
        filial=MANGABEIRA,
        data="2026-10-16",
        nota_inicial=1,
        nota_final=2,
        valor="9.00",
    )

    response = client.get(
        "/api/v1/historico",
        params={"mes": 10, "ano": 2026, "id_loja": MANAIRA, "page_size": 1},
    )

    assert response.status_code == 200
    body = response.json()
    assert len(body["itens"]) == 1
    assert body["total_lancamentos"] == 2
    assert body["total_notas"] == 15
    assert Decimal(str(body["soma_valores"])) == Decimal("150.50")
    assert body["page"] == 1
    assert body["page_size"] == 1


def test_excluidos_nao_aparecem_nem_entram_na_soma(
    client: TestClient, db_session: Session
) -> None:
    id_usuario = _inserir_usuario(db_session)
    _inserir_lancamento(
        db_session,
        id_usuario=id_usuario,
        filial=MANAIRA,
        data="2026-10-15",
        nota_inicial=1,
        nota_final=10,
        valor="100.00",
    )
    _inserir_lancamento(
        db_session,
        id_usuario=id_usuario,
        filial=MANAIRA,
        data="2026-10-16",
        nota_inicial=11,
        nota_final=20,
        valor="80.00",
        excluido=True,
    )

    response = client.get("/api/v1/historico", params={"id_loja": MANAIRA})

    assert response.status_code == 200
    body = response.json()
    assert body["total_lancamentos"] == 1
    assert body["total_notas"] == 10
    assert Decimal(str(body["soma_valores"])) == Decimal("100.00")
    assert all(item["nota_inicial"] != 11 for item in body["itens"])


def test_historico_com_10000_lancamentos_responde_em_ate_2s(
    client: TestClient, db_session: Session
) -> None:
    id_usuario = _inserir_usuario(db_session)
    valores = []
    for i in range(10_000):
        filial = LOJAS[i % len(LOJAS)]
        sequencia = i // len(LOJAS)
        nota = sequencia + 1
        valores.append(
            {
                "filial": filial,
                "data": "2026-10-15",
                "nota": nota,
                "id_usuario": id_usuario,
            }
        )
    db_session.execute(
        text(
            """
            INSERT INTO lancamento (
                codigo_filial,
                data_devolucao,
                nota_inicial,
                nota_final,
                valor_total,
                id_usuario_cadastro
            )
            VALUES (
                :filial,
                CAST(:data AS DATE),
                :nota,
                :nota,
                10.00,
                :id_usuario
            )
            """
        ),
        valores,
    )
    db_session.flush()

    inicio = time.perf_counter()
    response = client.get(
        "/api/v1/historico",
        params={"mes": 10, "ano": 2026, "page_size": 100},
    )
    duracao = time.perf_counter() - inicio

    assert response.status_code == 200
    assert response.json()["total_lancamentos"] == 10_000
    assert duracao <= 2
