from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class AlteracaoCampo(Base):
    __tablename__ = "alteracao_campo"

    id_alteracao: Mapped[int] = mapped_column(
        ForeignKey(
            "alteracao.id_alteracao",
            name="fk_alteracao_campo",
            ondelete="CASCADE",
        ),
        primary_key=True,
    )
    campo: Mapped[str] = mapped_column(String(30), primary_key=True)
    valor_anterior: Mapped[str | None] = mapped_column(String(60))
    valor_novo: Mapped[str | None] = mapped_column(String(60))
