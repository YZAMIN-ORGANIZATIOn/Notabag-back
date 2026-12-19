from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Identity,
    Integer,
    String,
    UniqueConstraint,
    true,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Usuario(Base):
    __tablename__ = "usuario"
    __table_args__ = (
        UniqueConstraint("login", name="uq_usuario_login"),
        CheckConstraint(
            "perfil IN ('digitador', 'lider', 'ti')",
            name="ck_usuario_perfil",
        ),
    )

    id_usuario: Mapped[int] = mapped_column(
        Integer, Identity(always=True), primary_key=True
    )
    login: Mapped[str] = mapped_column(String(30), nullable=False)
    nome: Mapped[str] = mapped_column(String(80), nullable=False)
    perfil: Mapped[str] = mapped_column(String(10), nullable=False)
    ativo: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )
