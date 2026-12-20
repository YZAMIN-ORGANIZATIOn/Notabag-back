"""carga inicial e nome unico das lojas

Revision ID: b73d939bfa1a
Revises: be6023d94fdf
Create Date: 2026-12-20 13:40:00.000000

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "b73d939bfa1a"
down_revision: str | Sequence[str] | None = "be6023d94fdf"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

LOJAS = (
    ("018901", "359.S. MANAIRA SHOP - PB"),
    ("01A301", "373.S. MANGABEIRA - PB"),
    ("01B801", "388.S. RECIFE - PE"),
    ("018101", "352.S. MIDWAY - RN"),
    ("01A501", "375.S. NATAL - RN"),
    ("017601", "345.S. RIOMAR RECIFE"),
    ("01D201", "403.S. PATTEO OLINDA - PE"),
)


def upgrade() -> None:
    op.create_unique_constraint("uq_filial_nome", "filial", ["nome"])
    op.drop_constraint("fk_lancamento_filial", "lancamento", type_="foreignkey")
    op.create_foreign_key(
        "fk_lancamento_filial",
        "lancamento",
        "filial",
        ["codigo_filial"],
        ["codigo"],
        onupdate="CASCADE",
    )
    for codigo, nome in LOJAS:
        op.execute(
            f"""
            INSERT INTO filial (codigo, nome, ativa)
            VALUES ('{codigo}', '{nome}', TRUE)
            ON CONFLICT (codigo) DO NOTHING
            """
        )


def downgrade() -> None:
    codigos = ", ".join(f"'{codigo}'" for codigo, _nome in LOJAS)
    op.execute(f"DELETE FROM filial WHERE codigo IN ({codigos})")
    op.drop_constraint("fk_lancamento_filial", "lancamento", type_="foreignkey")
    op.create_foreign_key(
        "fk_lancamento_filial",
        "lancamento",
        "filial",
        ["codigo_filial"],
        ["codigo"],
    )
    op.drop_constraint("uq_filial_nome", "filial", type_="unique")
