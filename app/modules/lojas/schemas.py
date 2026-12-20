import re

from pydantic import BaseModel, Field, field_validator

FILIAL_INVALIDA = "A filial precisa ter 6 letras maiúsculas ou números."
NOME_OBRIGATORIO = "O nome da loja é obrigatório."
_FILIAL_OK = re.compile(r"^[0-9A-Z]{6}$")


def _normalizar_filial(valor: object) -> object:
    if isinstance(valor, str):
        return valor.strip().upper()
    return valor


def _validar_filial(valor: str) -> str:
    if not _FILIAL_OK.fullmatch(valor):
        raise ValueError(FILIAL_INVALIDA)
    return valor


def _validar_nome(valor: str) -> str:
    nome = valor.strip()
    if not nome:
        raise ValueError(NOME_OBRIGATORIO)
    return nome


class LojaCreate(BaseModel):
    nome: str = Field(max_length=60)
    filial: str
    ativa: bool = True

    @field_validator("nome")
    @classmethod
    def nome_obrigatorio(cls, valor: str) -> str:
        return _validar_nome(valor)

    @field_validator("filial", mode="before")
    @classmethod
    def filial_maiuscula(cls, valor: object) -> object:
        return _normalizar_filial(valor)

    @field_validator("filial")
    @classmethod
    def filial_formato(cls, valor: str) -> str:
        return _validar_filial(valor)


class LojaUpdate(BaseModel):
    nome: str | None = Field(default=None, max_length=60)
    filial: str | None = None
    ativa: bool | None = None

    @field_validator("nome")
    @classmethod
    def nome_obrigatorio(cls, valor: str | None) -> str | None:
        if valor is None:
            return valor
        return _validar_nome(valor)

    @field_validator("filial", mode="before")
    @classmethod
    def filial_maiuscula(cls, valor: object) -> object:
        if valor is None:
            return valor
        return _normalizar_filial(valor)

    @field_validator("filial")
    @classmethod
    def filial_formato(cls, valor: str | None) -> str | None:
        if valor is None:
            return valor
        return _validar_filial(valor)


class LojaOut(BaseModel):
    id: str
    nome: str | None
    filial: str
    ativa: bool

    @classmethod
    def from_filial(cls, filial) -> "LojaOut":
        return cls(
            id=filial.codigo,
            nome=filial.nome,
            filial=filial.codigo,
            ativa=filial.ativa,
        )
