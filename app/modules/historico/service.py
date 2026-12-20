from datetime import date

from sqlalchemy.orm import Session

from app.modules.historico.repository import HistoricoRepository
from app.modules.historico.schemas import HistoricoItem, HistoricoOut
from app.shared.exceptions import BusinessRuleError

MES_SEM_ANO = "Informe o ano junto com o mês."
MES_INVALIDO = "O mês precisa estar entre 1 e 12."
PAGINA_INVALIDA = "A página precisa ser maior que zero."
TAMANHO_INVALIDO = "O tamanho da página precisa estar entre 1 e 100."


def _intervalo(mes: int | None, ano: int | None) -> tuple[date | None, date | None]:
    if mes is not None and (mes < 1 or mes > 12):
        raise BusinessRuleError(MES_INVALIDO)
    if mes is not None and ano is None:
        raise BusinessRuleError(MES_SEM_ANO)
    if ano is None:
        return None, None
    if mes is None:
        return date(ano, 1, 1), date(ano + 1, 1, 1)
    inicio = date(ano, mes, 1)
    if mes == 12:
        fim = date(ano + 1, 1, 1)
    else:
        fim = date(ano, mes + 1, 1)
    return inicio, fim


class HistoricoService:
    def __init__(self, db: Session) -> None:
        self.repository = HistoricoRepository(db)

    def listar(
        self,
        *,
        mes: int | None,
        ano: int | None,
        id_loja: str | None,
        page: int,
        page_size: int,
    ) -> HistoricoOut:
        if page < 1:
            raise BusinessRuleError(PAGINA_INVALIDA)
        if page_size < 1 or page_size > 100:
            raise BusinessRuleError(TAMANHO_INVALIDO)

        inicio, fim = _intervalo(mes, ano)
        itens, total_lancamentos, total_notas, soma_valores = self.repository.listar(
            inicio=inicio,
            fim=fim,
            id_loja=id_loja,
            page=page,
            page_size=page_size,
        )
        return HistoricoOut(
            itens=[HistoricoItem.model_validate(item) for item in itens],
            total_lancamentos=total_lancamentos,
            total_notas=total_notas,
            soma_valores=soma_valores,
            page=page,
            page_size=page_size,
        )
