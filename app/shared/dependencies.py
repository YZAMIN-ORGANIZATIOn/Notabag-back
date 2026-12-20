from typing import Annotated

from fastapi import Depends, Header
from sqlalchemy.orm import Session

from app.db.models.usuario import Usuario
from app.db.session import get_db
from app.modules.usuarios.service import UsuarioService

LOGIN_PADRAO = "sistema"


def get_usuario_atual(
    db: Annotated[Session, Depends(get_db)],
    x_usuario: Annotated[str | None, Header()] = None,
) -> Usuario:
    # Substituir pela leitura do token quando houver autenticação
    login = x_usuario or LOGIN_PADRAO
    return UsuarioService(db).get_ativo_by_login(login)


UsuarioAtual = Annotated[Usuario, Depends(get_usuario_atual)]

__all__ = ["UsuarioAtual", "get_db", "get_usuario_atual"]
