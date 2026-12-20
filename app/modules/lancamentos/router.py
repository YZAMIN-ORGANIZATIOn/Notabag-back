from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.modules.lancamentos.schemas import (
    ConferenciaOut,
    LancamentoConferir,
    LancamentoCreate,
    LancamentoOut,
)
from app.modules.lancamentos.service import LancamentoService
from app.shared.dependencies import UsuarioAtual, get_db

router = APIRouter(prefix="/lancamentos", tags=["lancamentos"])


def get_lancamento_service(
    db: Annotated[Session, Depends(get_db)],
) -> LancamentoService:
    return LancamentoService(db)


LancamentoServiceDep = Annotated[LancamentoService, Depends(get_lancamento_service)]


@router.post("/conferir", response_model=ConferenciaOut)
def conferir_lancamento(
    dados: LancamentoConferir,
    service: LancamentoServiceDep,
) -> ConferenciaOut:
    return service.conferir(dados)


@router.post("", response_model=LancamentoOut, status_code=201)
def criar_lancamento(
    dados: LancamentoCreate,
    service: LancamentoServiceDep,
    usuario: UsuarioAtual,
) -> LancamentoOut:
    return LancamentoOut.from_lancamento(service.criar(dados, usuario))
