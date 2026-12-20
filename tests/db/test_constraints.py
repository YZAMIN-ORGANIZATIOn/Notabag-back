from decimal import Decimal

import pytest
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

MANAIRA = "018901"
MANGABEIRA = "01A301"
DATA_DEVOLUCAO = "2026-10-15"
VALOR_MANAIRA = Decimal("125837.40")


def _constraint_name(exc: IntegrityError) -> str:
    orig = getattr(exc, "orig", None)
    diag = getattr(orig, "diag", None)
    name = getattr(diag, "constraint_name", None)
    if name:
        return name
    return str(exc)


def _seed_base(session: Session) -> int:
    session.execute(
        text(
            """
            INSERT INTO filial (codigo, nome) VALUES
                (:manaira, '359.S. MANAIRA SHOP - PB'),
                (:mangabeira, '373.S. MANGABEIRA - PB')
            ON CONFLICT (codigo) DO NOTHING
            """
        ),
        {"manaira": MANAIRA, "mangabeira": MANGABEIRA},
    )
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


def _insert_lancamento(
    session: Session,
    *,
    codigo_filial: str,
    nota_inicial: int,
    nota_final: int,
    valor_total: Decimal,
    id_usuario: int,
) -> int:
    return session.execute(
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
                :codigo_filial,
                CAST(:data_devolucao AS DATE),
                :nota_inicial,
                :nota_final,
                :valor_total,
                :id_usuario
            )
            RETURNING id_lancamento
            """
        ),
        {
            "codigo_filial": codigo_filial,
            "data_devolucao": DATA_DEVOLUCAO,
            "nota_inicial": nota_inicial,
            "nota_final": nota_final,
            "valor_total": valor_total,
            "id_usuario": id_usuario,
        },
    ).scalar_one()


def test_pytest_roda_contra_postgresql(db_session: Session) -> None:
    dialect = db_session.get_bind().dialect.name
    assert dialect == "postgresql"


def test_lanca_1628_1682_manaira(db_session: Session) -> None:
    id_usuario = _seed_base(db_session)
    id_lancamento = _insert_lancamento(
        db_session,
        codigo_filial=MANAIRA,
        nota_inicial=1628,
        nota_final=1682,
        valor_total=VALOR_MANAIRA,
        id_usuario=id_usuario,
    )
    db_session.flush()

    row = db_session.execute(
        text(
            """
            SELECT nota_inicial, nota_final, valor_total
            FROM lancamento
            WHERE id_lancamento = :id_lancamento
            """
        ),
        {"id_lancamento": id_lancamento},
    ).one()
    assert row.nota_inicial == 1628
    assert row.nota_final == 1682
    assert row.valor_total == VALOR_MANAIRA


def test_lanca_1680_1700_manaira_sobreposto(db_session: Session) -> None:
    id_usuario = _seed_base(db_session)
    _insert_lancamento(
        db_session,
        codigo_filial=MANAIRA,
        nota_inicial=1628,
        nota_final=1682,
        valor_total=VALOR_MANAIRA,
        id_usuario=id_usuario,
    )
    db_session.flush()

    with pytest.raises(IntegrityError) as exc:
        _insert_lancamento(
            db_session,
            codigo_filial=MANAIRA,
            nota_inicial=1680,
            nota_final=1700,
            valor_total=Decimal("100.00"),
            id_usuario=id_usuario,
        )
        db_session.flush()

    assert "ex_lancamento_sobreposto" in _constraint_name(exc.value)


def test_lanca_1628_1682_mangabeira(db_session: Session) -> None:
    id_usuario = _seed_base(db_session)
    _insert_lancamento(
        db_session,
        codigo_filial=MANAIRA,
        nota_inicial=1628,
        nota_final=1682,
        valor_total=VALOR_MANAIRA,
        id_usuario=id_usuario,
    )
    id_lancamento = _insert_lancamento(
        db_session,
        codigo_filial=MANGABEIRA,
        nota_inicial=1628,
        nota_final=1682,
        valor_total=VALOR_MANAIRA,
        id_usuario=id_usuario,
    )
    db_session.flush()

    codigo = db_session.execute(
        text("SELECT codigo_filial FROM lancamento WHERE id_lancamento = :id"),
        {"id": id_lancamento},
    ).scalar_one()
    assert codigo == MANGABEIRA


def test_lanca_900_855_recusa_ck_lancamento_notas(db_session: Session) -> None:
    id_usuario = _seed_base(db_session)

    with pytest.raises(IntegrityError) as exc:
        _insert_lancamento(
            db_session,
            codigo_filial=MANAIRA,
            nota_inicial=900,
            nota_final=855,
            valor_total=VALOR_MANAIRA,
            id_usuario=id_usuario,
        )
        db_session.flush()

    assert "ck_lancamento_notas" in _constraint_name(exc.value)


def test_lanca_valor_zero_recusa_ck_lancamento_valor(db_session: Session) -> None:
    id_usuario = _seed_base(db_session)

    with pytest.raises(IntegrityError) as exc:
        _insert_lancamento(
            db_session,
            codigo_filial=MANAIRA,
            nota_inicial=1628,
            nota_final=1682,
            valor_total=Decimal("0"),
            id_usuario=id_usuario,
        )
        db_session.flush()

    assert "ck_lancamento_valor" in _constraint_name(exc.value)


def test_excluir_primeiro_e_relancar_mesmo_intervalo(db_session: Session) -> None:
    id_usuario = _seed_base(db_session)
    id_primeiro = _insert_lancamento(
        db_session,
        codigo_filial=MANAIRA,
        nota_inicial=1628,
        nota_final=1682,
        valor_total=VALOR_MANAIRA,
        id_usuario=id_usuario,
    )
    db_session.execute(
        text("UPDATE lancamento SET excluido = TRUE WHERE id_lancamento = :id"),
        {"id": id_primeiro},
    )
    id_novo = _insert_lancamento(
        db_session,
        codigo_filial=MANAIRA,
        nota_inicial=1628,
        nota_final=1682,
        valor_total=VALOR_MANAIRA,
        id_usuario=id_usuario,
    )
    db_session.flush()

    ativos = (
        db_session.execute(
            text(
                """
            SELECT id_lancamento
            FROM lancamento
            WHERE codigo_filial = :codigo AND NOT excluido
            """
            ),
            {"codigo": MANAIRA},
        )
        .scalars()
        .all()
    )
    assert ativos == [id_novo]


def test_vw_historico_retorna_dois_lancamentos_com_55_notas(
    db_session: Session,
) -> None:
    id_usuario = _seed_base(db_session)
    _insert_lancamento(
        db_session,
        codigo_filial=MANAIRA,
        nota_inicial=1628,
        nota_final=1682,
        valor_total=VALOR_MANAIRA,
        id_usuario=id_usuario,
    )
    _insert_lancamento(
        db_session,
        codigo_filial=MANGABEIRA,
        nota_inicial=1628,
        nota_final=1682,
        valor_total=VALOR_MANAIRA,
        id_usuario=id_usuario,
    )
    db_session.flush()

    rows = db_session.execute(
        text("SELECT qtd_notas FROM vw_historico ORDER BY id_lancamento")
    ).all()
    assert len(rows) == 2
    assert [row.qtd_notas for row in rows] == [55, 55]
