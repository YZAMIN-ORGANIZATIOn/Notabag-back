from fastapi import Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.modules.lancamentos.schemas import NOTA_FINAL_MENOR, ConferenciaOut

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


def erros_por_campo(exc: RequestValidationError) -> dict[str, str]:
    return {_campo(erro): _mensagem(erro) for erro in exc.errors()}


async def validation_error_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    if request.url.path.endswith("/lancamentos/conferir"):
        corpo = ConferenciaOut(ok=False, erros=erros_por_campo(exc))
        return JSONResponse(status_code=200, content=corpo.model_dump())

    detalhe = [
        {"campo": _campo(erro), "mensagem": _mensagem(erro)} for erro in exc.errors()
    ]
    return JSONResponse(status_code=422, content={"detail": detalhe})
