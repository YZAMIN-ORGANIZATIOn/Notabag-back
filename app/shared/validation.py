from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.modules.lancamentos.schemas import NOTA_FINAL_MENOR

MENSAGENS_PADRAO = {
    "missing": "Este campo é obrigatório.",
    "int_parsing": "Informe um número inteiro.",
    "date_parsing": "Informe uma data válida.",
    "date_from_datetime_parsing": "Informe uma data válida.",
    "decimal_parsing": "Informe um valor válido, como 1.234,56.",
}


def _campo(erro: dict) -> str:
    loc = [str(parte) for parte in erro.get("loc", []) if parte != "body"]
    mensagem = str(erro.get("msg", ""))
    if NOTA_FINAL_MENOR in mensagem:
        return "nota_final"
    if loc:
        return loc[-1]
    return "geral"


def _mensagem(erro: dict) -> str:
    mensagem = str(erro.get("msg", "Dado inválido."))
    if mensagem.startswith("Value error, "):
        return mensagem.removeprefix("Value error, ")
    return MENSAGENS_PADRAO.get(str(erro.get("type", "")), mensagem)


async def validation_error_handler(
    _request: Request, exc: RequestValidationError
) -> JSONResponse:
    detalhe = [
        {"campo": _campo(erro), "mensagem": _mensagem(erro)} for erro in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": detalhe})
