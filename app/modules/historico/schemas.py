from datetime import date, datetime
from decimal import Decimal

from pydantic import BaseModel


class HistoricoItem(BaseModel):
    id_lancamento: int
    loja: str | None
    filial: str
    nota_inicial: int
    nota_final: int
    qtd_notas: int
    data_devolucao: date
    valor_total: Decimal
    cadastrado_por: str
    cadastrado_em: datetime


class HistoricoOut(BaseModel):
    itens: list[HistoricoItem]
    total_lancamentos: int
    total_notas: int
    soma_valores: Decimal
    page: int
    page_size: int
