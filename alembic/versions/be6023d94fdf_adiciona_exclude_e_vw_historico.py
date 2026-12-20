"""adiciona exclude e vw_historico

Revision ID: be6023d94fdf
Revises: 6cfb56e3a616
Create Date: 2026-12-20 13:28:55.177258

"""

from collections.abc import Sequence

from alembic import op

# revision identifiers, used by Alembic.
revision: str = "be6023d94fdf"
down_revision: str | Sequence[str] | None = "6cfb56e3a616"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS btree_gist")
    op.execute(
        """
        ALTER TABLE lancamento
        ADD CONSTRAINT ex_lancamento_sobreposto
        EXCLUDE USING gist (
            codigo_filial WITH =,
            int4range(nota_inicial, nota_final, '[]') WITH &&
        ) WHERE (NOT excluido)
        """
    )
    op.execute(
        """
        CREATE VIEW vw_historico AS
        SELECT l.id_lancamento,
               f.nome AS loja,
               l.codigo_filial AS filial,
               l.nota_inicial,
               l.nota_final,
               l.nota_final - l.nota_inicial + 1 AS qtd_notas,
               l.data_devolucao,
               l.valor_total,
               u.nome AS cadastrado_por,
               l.cadastrado_em
        FROM lancamento l
        JOIN filial f ON f.codigo = l.codigo_filial
        JOIN usuario u ON u.id_usuario = l.id_usuario_cadastro
        WHERE NOT l.excluido
        """
    )


def downgrade() -> None:
    op.execute("DROP VIEW IF EXISTS vw_historico")
    op.execute(
        "ALTER TABLE lancamento DROP CONSTRAINT IF EXISTS ex_lancamento_sobreposto"
    )
