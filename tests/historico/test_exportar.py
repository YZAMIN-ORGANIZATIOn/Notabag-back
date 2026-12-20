import csv
import io
from datetime import datetime

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session
from tests.historico.test_historico import (
    MANAIRA,
    MANGABEIRA,
    _inserir_lancamento,
    _inserir_usuario,
)

BOM = "\ufeff"
CABECALHO = (
    "Loja;Filial;Nota inicial;Nota final;Qtd notas;Data;Valor total;"
    "Cadastrado por;Cadastrado em"
)


def _linhas(conteudo: str) -> list[list[str]]:
    texto = conteudo.removeprefix(BOM)
    return list(csv.reader(io.StringIO(texto), delimiter=";"))


def test_exportar_csv_abre_no_excel_com_acentos(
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

    response = client.get(
        "/api/v1/historico/exportar.csv",
        params={"mes": 10, "ano": 2026, "id_loja": MANAIRA},
    )

    assert response.status_code == 200
    assert response.headers["content-type"].startswith("text/csv")
    assert (
        response.headers["content-disposition"]
        == 'attachment; filename="historico_2026-10_018901.csv"'
    )
    bruto = response.content
    assert bruto.startswith(b"\xef\xbb\xbf")
    texto = bruto.decode("utf-8-sig")
    assert CABECALHO in texto.splitlines()[0]
    assert "Usuário do sistema" in texto
    linhas = _linhas(response.text)
    assert linhas[0] == [
        "Loja",
        "Filial",
        "Nota inicial",
        "Nota final",
        "Qtd notas",
        "Data",
        "Valor total",
        "Cadastrado por",
        "Cadastrado em",
    ]


def test_exportar_mesmos_registros_da_tela(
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
    filtros = {"mes": 10, "ano": 2026, "id_loja": MANAIRA}

    tela = client.get("/api/v1/historico", params=filtros)
    arquivo = client.get("/api/v1/historico/exportar.csv", params=filtros)

    assert tela.status_code == 200
    assert arquivo.status_code == 200
    itens = tela.json()["itens"]
    linhas = _linhas(arquivo.text)
    dados = linhas[1:-1]
    assert len(dados) == len(itens) == 1
    assert dados[0][1] == itens[0]["filial"]
    assert dados[0][2] == str(itens[0]["nota_inicial"])
    assert dados[0][3] == str(itens[0]["nota_final"])


def test_exportar_datas_e_valores_no_formato_brasileiro(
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

    response = client.get(
        "/api/v1/historico/exportar.csv",
        params={"mes": 10, "ano": 2026, "id_loja": MANAIRA},
    )

    assert response.status_code == 200
    linha = _linhas(response.text)[1]
    assert linha[5] == "15/10/2026"
    assert linha[6] == "125837,40"
    datetime.strptime(linha[8], "%d/%m/%Y %H:%M:%S")


def test_exportar_linha_de_total_no_final(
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

    response = client.get(
        "/api/v1/historico/exportar.csv",
        params={"mes": 10, "ano": 2026, "id_loja": MANAIRA},
    )

    assert response.status_code == 200
    linhas = _linhas(response.text)
    assert len(linhas) == 4
    total = linhas[-1]
    assert total[0] == "Total (2 lançamentos)"
    assert total[4] == "15"
    assert total[6] == "150,50"
