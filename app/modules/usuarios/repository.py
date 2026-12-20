from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.usuario import Usuario


class UsuarioRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_login(self, login: str) -> Usuario | None:
        return self.db.scalar(select(Usuario).where(Usuario.login == login))
