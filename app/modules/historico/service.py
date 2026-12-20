import csv
import io
from collections.abc import Iterator
from datetime import date, datetime
from decimal import Decimal

from sqlalchemy.orm import Session

from app.modules.historico.repository import HistoricoRepository
from app.modules.historico.schemas import HistoricoItem, HistoricoOut
from app.shared.exceptions import BusinessRuleError

MES_SEM_ANO = "Informe o ano junto com o mês."
MES_INVALIDO = "O mês precisa estar entre 1 e 12."
PAGINA_INVALIDA = "A página precisa ser maior que zero."
TAMANHO_INVALIDO = "O tamanho da página precisa estar entre 1 e 100."
COLUNAS_CSV = (
    "Loja",
    "Filial",
    "Nota inicial",
    "Nota final",
    "Qtd notas",
    "Data",
    "Valor total",
    "Cadastrado por",
    "Cadastrado em",
)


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


def _nome_arquivo(mes: int | None, ano: int | None, id_loja: str | None) -> str:
    partes = ["historico"]
    if ano is not None and mes is not None:
        partes.append(f"{ano:04d}-{mes:02d}")
    elif ano is not None:
        partes.append(f"{ano:04d}")
    if id_loja:
        partes.append(id_loja)
    return "_".join(partes) + ".csv"


def _data_br(valor: date) -> str:
    return valor.strftime("%d/%m/%Y")


def _data_hora_br(valor: datetime) -> str:
    return valor.strftime("%d/%m/%Y %H:%M:%S")


def _valor_br(valor: Decimal) -> str:
    return f"{valor:.2f}".replace(".", ",")


def _linha_csv(valores: list[str]) -> str:
    buffer = io.StringIO()
    csv.writer(buffer, delimiter=";", lineterminator="\n").writerow(valores)
    return buffer.getvalue()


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

    def exportar(
        self,
        *,
        mes: int | None,
        ano: int | None,
        id_loja: str | None,
    ) -> tuple[Iterator[str], str]:
        inicio, fim = _intervalo(mes, ano)
        itens, total_lancamentos, total_notas, soma_valores = (
            self.repository.listar_todos(
                inicio=inicio,
                fim=fim,
                id_loja=id_loja,
            )
        )
        return (
            self._csv(itens, total_lancamentos, total_notas, soma_valores),
            _nome_arquivo(mes, ano, id_loja),
        )

    def _csv(
        self,
        itens: list[dict],
        total_lancamentos: int,
        total_notas: int,
        soma_valores: Decimal,
    ) -> Iterator[str]:
        yield "\ufeff"
        yield _linha_csv(list(COLUNAS_CSV))
        for item in itens:
            loja = item["loja"] or ""
            yield _linha_csv(
                [
                    loja,
                    item["filial"],
                    str(item["nota_inicial"]),
                    str(item["nota_final"]),
                    str(item["qtd_notas"]),
                    _data_br(item["data_devolucao"]),
                    _valor_br(Decimal(item["valor_total"])),
                    item["cadastrado_por"],
                    _data_hora_br(item["cadastrado_em"]),
                ]
            )
        yield _linha_csv(
            [
                f"Total ({total_lancamentos} lançamentos)",
                "",
                "",
                "",
                str(total_notas),
                "",
                _valor_br(soma_valores),
                "",
                "",
            ]
        )
