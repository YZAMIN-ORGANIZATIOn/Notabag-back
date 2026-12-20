"""indices do historico

Revision ID: e5b5afdccb7d
Revises: b73d939bfa1a
Create Date: 2026-12-20 14:02:31.586198

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "e5b5afdccb7d"
down_revision: str | Sequence[str] | None = "b73d939bfa1a"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_index("ix_lancamento_data", "lancamento", ["data_devolucao"])
    op.create_index(
        "ix_lancamento_loja_data",
        "lancamento",
        ["codigo_filial", "data_devolucao"],
    )


def downgrade() -> None:
    op.drop_index("ix_lancamento_loja_data", table_name="lancamento")
    op.drop_index("ix_lancamento_data", table_name="lancamento")
