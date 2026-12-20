from datetime import date, datetime
from decimal import Decimal

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    Identity,
    Integer,
    Numeric,
    String,
    false,
    func,
    text,
)
from sqlalchemy.dialects.postgresql import ExcludeConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base


class Lancamento(Base):
    __tablename__ = "lancamento"
    __table_args__ = (
        CheckConstraint(
            "nota_inicial > 0 AND nota_final >= nota_inicial",
            name="ck_lancamento_notas",
        ),
        CheckConstraint("valor_total > 0", name="ck_lancamento_valor"),
        ExcludeConstraint(
            ("codigo_filial", "="),
            (text("int4range(nota_inicial, nota_final, '[]')"), "&&"),
            name="ex_lancamento_sobreposto",
            using="gist",
            where=text("NOT excluido"),
        ),
    )

    id_lancamento: Mapped[int] = mapped_column(
        Integer, Identity(always=True), primary_key=True
    )
    codigo_filial: Mapped[str] = mapped_column(
        String(6),
        ForeignKey(
            "filial.codigo",
            name="fk_lancamento_filial",
            onupdate="CASCADE",
        ),
        nullable=False,
    )
    data_devolucao: Mapped[date] = mapped_column(Date, nullable=False)
    nota_inicial: Mapped[int] = mapped_column(Integer, nullable=False)
    nota_final: Mapped[int] = mapped_column(Integer, nullable=False)
    valor_total: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    id_usuario_cadastro: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("usuario.id_usuario", name="fk_lancamento_usuario"),
        nullable=False,
    )
    cadastrado_em: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, server_default=func.current_timestamp()
    )
    excluido: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=False, server_default=false()
    )
