"""usuario sistema

Revision ID: f1a2b3c4d5e6
Revises: e5b5afdccb7d
Create Date: 2026-12-20 14:30:00.000000

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "f1a2b3c4d5e6"
down_revision: str | Sequence[str] | None = "e5b5afdccb7d"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute(
        """
        INSERT INTO usuario (login, nome, perfil, ativo)
        VALUES ('sistema', 'Usuário do sistema', 'ti', TRUE)
        ON CONFLICT (login) DO NOTHING
        """
    )


def downgrade() -> None:
    op.execute("DELETE FROM usuario WHERE login = 'sistema'")
