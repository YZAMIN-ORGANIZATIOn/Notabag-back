import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from typing import Self

from pydantic import BaseModel, Field, field_validator, model_validator

FILIAL_INVALIDA = "A filial precisa ter 6 letras maiúsculas ou números."
NOTA_INICIAL_INVALIDA = "A nota inicial precisa ser maior que zero."
NOTA_FINAL_INVALIDA = "A nota final precisa ser maior que zero."
NOTA_FINAL_MENOR = "A nota final precisa ser igual ou maior que a nota inicial."
VALOR_INVALIDO = "Informe um valor válido, como 1.234,56."
VALOR_NAO_POSITIVO = "O valor precisa ser maior que zero."
_FILIAL_OK = re.compile(r"^[0-9A-Z]{6}$")


def converter_valor_br(valor: object) -> Decimal:
    if isinstance(valor, Decimal):
        numero = valor
    elif isinstance(valor, bool):
        raise ValueError(VALOR_INVALIDO)
    elif isinstance(valor, int):
        numero = Decimal(valor)
    elif isinstance(valor, float):
        numero = Decimal(str(valor))
    elif isinstance(valor, str):
        texto = valor.strip().replace("R$", "").replace("r$", "").replace(" ", "")
        if not texto:
            raise ValueError(VALOR_INVALIDO)
        if "," in texto:
            texto = texto.replace(".", "").replace(",", ".")
        try:
            numero = Decimal(texto)
        except InvalidOperation as exc:
            raise ValueError(VALOR_INVALIDO) from exc
    else:
        raise ValueError(VALOR_INVALIDO)

    if numero <= 0:
        raise ValueError(VALOR_NAO_POSITIVO)
    return numero.quantize(Decimal("0.01"))


def formatar_valor_br(valor: Decimal) -> str:
    texto = f"{valor:,.2f}"
    return "R$ " + texto.replace(",", "X").replace(".", ",").replace("X", ".")


class LancamentoCreate(BaseModel):
    id_loja: str
    filial: str
    data_devolucao: date
    nota_inicial: int
    nota_final: int
    valor_total: Decimal

    @field_validator("filial", mode="before")
    @classmethod
    def filial_maiuscula(cls, valor: object) -> object:
        if isinstance(valor, str):
            return valor.strip().upper()
        return valor

    @field_validator("filial")
    @classmethod
    def filial_formato(cls, valor: str) -> str:
        if not _FILIAL_OK.fullmatch(valor):
            raise ValueError(FILIAL_INVALIDA)
        return valor

    @field_validator("nota_inicial")
    @classmethod
    def nota_inicial_positiva(cls, valor: int) -> int:
        if valor <= 0:
            raise ValueError(NOTA_INICIAL_INVALIDA)
        return valor

    @field_validator("nota_final")
    @classmethod
    def nota_final_positiva(cls, valor: int) -> int:
        if valor <= 0:
            raise ValueError(NOTA_FINAL_INVALIDA)
        return valor

    @field_validator("valor_total", mode="before")
    @classmethod
    def valor_total_br(cls, valor: object) -> Decimal:
        return converter_valor_br(valor)

    @model_validator(mode="after")
    def nota_final_maior_ou_igual(self) -> Self:
        if self.nota_final < self.nota_inicial:
            raise ValueError(NOTA_FINAL_MENOR)
        return self


class LancamentoConferir(LancamentoCreate):
    id_lancamento: int | None = None


class ConferenciaOut(BaseModel):
    ok: bool
    qtd_notas: int | None = None
    frase: str | None = None
    erros: dict[str, str] = Field(default_factory=dict)


class LancamentoOut(BaseModel):
    id_lancamento: int
    id_loja: str
    filial: str
    data_devolucao: date
    nota_inicial: int
    nota_final: int
    qtd_notas: int
    valor_total: Decimal
    id_usuario_cadastro: int
    cadastrado_em: datetime

    @classmethod
    def from_lancamento(cls, lancamento) -> "LancamentoOut":
        return cls(
            id_lancamento=lancamento.id_lancamento,
            id_loja=lancamento.codigo_filial,
            filial=lancamento.codigo_filial,
            data_devolucao=lancamento.data_devolucao,
            nota_inicial=lancamento.nota_inicial,
            nota_final=lancamento.nota_final,
            qtd_notas=lancamento.nota_final - lancamento.nota_inicial + 1,
            valor_total=lancamento.valor_total,
            id_usuario_cadastro=lancamento.id_usuario_cadastro,
            cadastrado_em=lancamento.cadastrado_em,
        )
