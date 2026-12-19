from datetime import datetime

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Identity,
    Integer,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Alteracao(Base):
    __tablename__ = "alteracao"
    __table_args__ = (
        CheckConstraint(
            "acao IN ('cadastro', 'edicao', 'exclusao')",
            name="ck_alteracao_acao",
        ),
    )

    id_alteracao: Mapped[int] = mapped_column(
        Integer, Identity(always=True), primary_key=True
    )
    id_lancamento: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("lancamento.id_lancamento", name="fk_alteracao_lancamento"),
        nullable=False,
    )
    id_usuario: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("usuario.id_usuario", name="fk_alteracao_usuario"),
        nullable=False,
    )
    acao: Mapped[str] = mapped_column(String(10), nullable=False)
    data_hora: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.current_timestamp()
    )
