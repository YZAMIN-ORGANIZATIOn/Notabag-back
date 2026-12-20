import pytest
from app.modules.auditoria.service import AuditoriaService
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

MANAIRA = "018901"
DATA_DEVOLUCAO = "2026-10-15"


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


def _criar(client: TestClient) -> dict:
    response = client.post("/api/v1/lancamentos", json=_payload())
    assert response.status_code == 201
    return response.json()


def _contar_alteracoes(session: Session, id_lancamento: int) -> int:
    return session.execute(
        text("SELECT COUNT(*) FROM alteracao WHERE id_lancamento = :id"),
        {"id": id_lancamento},
    ).scalar_one()


def test_cadastro_edicao_exclusao_geram_uma_alteracao_cada(
    client: TestClient, db_session: Session
) -> None:
    _inserir_usuario(db_session)
    criado = _criar(client)
    id_lancamento = criado["id_lancamento"]
    assert _contar_alteracoes(db_session, id_lancamento) == 1

    patch = client.patch(
        f"/api/v1/lancamentos/{id_lancamento}",
        json=_payload(valor_total="200,00"),
    )
    assert patch.status_code == 200
    assert _contar_alteracoes(db_session, id_lancamento) == 2

    delete = client.delete(f"/api/v1/lancamentos/{id_lancamento}")
    assert delete.status_code == 204
    assert _contar_alteracoes(db_session, id_lancamento) == 3


def test_edicao_gera_um_campo_por_valor_realmente_alterado(
    client: TestClient, db_session: Session
) -> None:
    _inserir_usuario(db_session)
    criado = _criar(client)
    id_lancamento = criado["id_lancamento"]

    patch = client.patch(
        f"/api/v1/lancamentos/{id_lancamento}",
        json=_payload(valor_total="200,00"),
    )
    assert patch.status_code == 200

    campos = (
        db_session.execute(
            text(
                """
            SELECT campo
            FROM alteracao_campo
            JOIN alteracao ON alteracao.id_alteracao = alteracao_campo.id_alteracao
            WHERE alteracao.id_lancamento = :id AND alteracao.acao = 'edicao'
            """
            ),
            {"id": id_lancamento},
        )
        .scalars()
        .all()
    )
    assert campos == ["valor_total"]


def test_editar_sem_mudar_intervalo_nao_acusa_sobreposicao_consigo(
    client: TestClient, db_session: Session
) -> None:
    _inserir_usuario(db_session)
    criado = _criar(client)

    patch = client.patch(
        f"/api/v1/lancamentos/{criado['id_lancamento']}",
        json=_payload(valor_total="130.000,00"),
    )

    assert patch.status_code == 200
    assert patch.json()["nota_inicial"] == 1628
    assert patch.json()["nota_final"] == 1682


def test_exclusao_mantem_linha_com_excluido_true(
    client: TestClient, db_session: Session
) -> None:
    _inserir_usuario(db_session)
    criado = _criar(client)
    id_lancamento = criado["id_lancamento"]

    delete = client.delete(f"/api/v1/lancamentos/{id_lancamento}")
    assert delete.status_code == 204

    linha = db_session.execute(
        text(
            """
            SELECT excluido
            FROM lancamento
            WHERE id_lancamento = :id
            """
        ),
        {"id": id_lancamento},
    ).one()
    assert linha.excluido is True

    assert client.get(f"/api/v1/lancamentos/{id_lancamento}").status_code == 404
    assert (
        client.patch(
            f"/api/v1/lancamentos/{id_lancamento}", json=_payload()
        ).status_code
        == 404
    )
    assert client.delete(f"/api/v1/lancamentos/{id_lancamento}").status_code == 404


def test_falha_na_auditoria_nao_grava_lancamento(
    client: TestClient, db_session: Session, monkeypatch: pytest.MonkeyPatch
) -> None:
    _inserir_usuario(db_session)

    def _falhar(*_args, **_kwargs):
        raise RuntimeError("falha na auditoria")

    monkeypatch.setattr(AuditoriaService, "registrar", _falhar)

    with pytest.raises(RuntimeError, match="falha na auditoria"):
        client.post("/api/v1/lancamentos", json=_payload())

    db_session.rollback()
    total = db_session.execute(text("SELECT COUNT(*) FROM lancamento")).scalar_one()
    assert total == 0
