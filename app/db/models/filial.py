from sqlalchemy import Boolean, CheckConstraint, String, UniqueConstraint, true
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Filial(Base):
    __tablename__ = "filial"
    __table_args__ = (
        UniqueConstraint("nome", name="uq_filial_nome"),
        CheckConstraint("codigo ~ '^[0-9A-Z]{6}$'", name="ck_filial_codigo"),
    )

    codigo: Mapped[str] = mapped_column(String(6), primary_key=True)
    nome: Mapped[str | None] = mapped_column(String(60))
    ativa: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default=true()
    )
