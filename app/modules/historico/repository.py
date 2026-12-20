from datetime import date
from decimal import Decimal

from sqlalchemy import text
from sqlalchemy.orm import Session


class HistoricoRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def listar(
        self,
        *,
        inicio: date | None,
        fim: date | None,
        id_loja: str | None,
        page: int,
        page_size: int,
    ) -> tuple[list[dict], int, int, Decimal]:
        where, params = self._filtros(inicio, fim, id_loja)
        totais = self.db.execute(
            text(
                f"""
                SELECT
                    COUNT(*) AS total_lancamentos,
                    COALESCE(SUM(qtd_notas), 0) AS total_notas,
                    COALESCE(SUM(valor_total), 0) AS soma_valores
                FROM vw_historico
                {where}
                """
            ),
            params,
        ).one()

        params_pagina = {
            **params,
            "limit": page_size,
            "offset": (page - 1) * page_size,
        }
        itens = self.db.execute(
            text(
                f"""
                SELECT
                    id_lancamento,
                    loja,
                    filial,
                    nota_inicial,
                    nota_final,
                    qtd_notas,
                    data_devolucao,
                    valor_total,
                    cadastrado_por,
                    cadastrado_em
                FROM vw_historico
                {where}
                ORDER BY data_devolucao DESC, id_lancamento DESC
                LIMIT :limit OFFSET :offset
                """
            ),
            params_pagina,
        ).mappings()

        return (
            [dict(item) for item in itens],
            int(totais.total_lancamentos),
            int(totais.total_notas),
            Decimal(totais.soma_valores),
        )

    def listar_todos(
        self,
        *,
        inicio: date | None,
        fim: date | None,
        id_loja: str | None,
    ) -> tuple[list[dict], int, int, Decimal]:
        where, params = self._filtros(inicio, fim, id_loja)
        totais = self.db.execute(
            text(
                f"""
                SELECT
                    COUNT(*) AS total_lancamentos,
                    COALESCE(SUM(qtd_notas), 0) AS total_notas,
                    COALESCE(SUM(valor_total), 0) AS soma_valores
                FROM vw_historico
                {where}
                """
            ),
            params,
        ).one()
        itens = self.db.execute(
            text(
                f"""
                SELECT
                    id_lancamento,
                    loja,
                    filial,
                    nota_inicial,
                    nota_final,
                    qtd_notas,
                    data_devolucao,
                    valor_total,
                    cadastrado_por,
                    cadastrado_em
                FROM vw_historico
                {where}
                ORDER BY data_devolucao DESC, id_lancamento DESC
                """
            ),
            params,
        ).mappings()
        return (
            [dict(item) for item in itens],
            int(totais.total_lancamentos),
            int(totais.total_notas),
            Decimal(totais.soma_valores),
        )

    def _filtros(
        self,
        inicio: date | None,
        fim: date | None,
        id_loja: str | None,
    ) -> tuple[str, dict]:
        clausulas: list[str] = []
        params: dict = {}
        if inicio is not None:
            clausulas.append("data_devolucao >= :inicio")
            params["inicio"] = inicio
        if fim is not None:
            clausulas.append("data_devolucao < :fim")
            params["fim"] = fim
        if id_loja is not None:
            clausulas.append("filial = :id_loja")
            params["id_loja"] = id_loja
        where = f"WHERE {' AND '.join(clausulas)}" if clausulas else ""
        return where, params
