"""Importa os models para registrar as 5 tabelas no metadata do SQLAlchemy."""

from app.db.models.alteracao import Alteracao
from app.db.models.alteracao_campo import AlteracaoCampo
from app.db.models.filial import Filial
from app.db.models.lancamento import Lancamento
from app.db.models.usuario import Usuario

__all__ = [
    "Alteracao",
    "AlteracaoCampo",
    "Filial",
    "Lancamento",
    "Usuario",
]
