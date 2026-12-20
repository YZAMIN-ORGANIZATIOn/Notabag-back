from sqlalchemy.orm import Session

from app.db.models.usuario import Usuario
from app.modules.usuarios.repository import UsuarioRepository
from app.shared.exceptions import AppError

USUARIO_NAO_ENCONTRADO = "Usuário não encontrado ou inativo"


class UsuarioService:
    def __init__(self, db: Session) -> None:
        self.repository = UsuarioRepository(db)

    def get_ativo_by_login(self, login: str) -> Usuario:
        usuario = self.repository.get_by_login(login)
        if usuario is None or not usuario.ativo:
            raise AppError(USUARIO_NAO_ENCONTRADO)
        return usuario
