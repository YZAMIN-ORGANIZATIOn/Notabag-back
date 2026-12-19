from app.db.all_models import (
    Alteracao,
    AlteracaoCampo,
    Filial,
    Lancamento,
    Usuario,
)
from app.db.base import Base


def test_import_all_models() -> None:
    import app.db.all_models as all_models

    assert all_models.Filial is Filial
    assert all_models.Usuario is Usuario
    assert all_models.Lancamento is Lancamento
    assert all_models.Alteracao is Alteracao
    assert all_models.AlteracaoCampo is AlteracaoCampo


def test_table_and_column_names_match_physical_model() -> None:
    assert set(Base.metadata.tables) == {
        "filial",
        "usuario",
        "lancamento",
        "alteracao",
        "alteracao_campo",
    }

    assert list(Filial.__table__.c.keys()) == ["codigo", "nome", "ativa"]
    assert list(Usuario.__table__.c.keys()) == [
        "id_usuario",
        "login",
        "nome",
        "perfil",
        "ativo",
    ]
    assert list(Lancamento.__table__.c.keys()) == [
        "id_lancamento",
        "codigo_filial",
        "data_devolucao",
        "nota_inicial",
        "nota_final",
        "valor_total",
        "id_usuario_cadastro",
        "cadastrado_em",
        "excluido",
    ]
    assert list(Alteracao.__table__.c.keys()) == [
        "id_alteracao",
        "id_lancamento",
        "id_usuario",
        "acao",
        "data_hora",
    ]
    assert list(AlteracaoCampo.__table__.c.keys()) == [
        "id_alteracao",
        "campo",
        "valor_anterior",
        "valor_novo",
    ]


def test_lancamento_does_not_have_quantidade_notas() -> None:
    assert "quantidade_notas" not in Lancamento.__table__.c
    assert "quantidade" not in Lancamento.__table__.c
