from typing import Annotated

from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.modules.auditoria.schemas import AlteracaoOut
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


@router.get("/{id_lancamento}/alteracoes", response_model=list[AlteracaoOut])
def listar_alteracoes(
    id_lancamento: int, service: LancamentoServiceDep
) -> list[AlteracaoOut]:
    return service.listar_alteracoes(id_lancamento)


@router.get("/{id_lancamento}", response_model=LancamentoOut)
def obter_lancamento(
    id_lancamento: int, service: LancamentoServiceDep
) -> LancamentoOut:
    return LancamentoOut.from_lancamento(service.obter(id_lancamento))


@router.patch("/{id_lancamento}", response_model=LancamentoOut)
def atualizar_lancamento(
    id_lancamento: int,
    dados: LancamentoCreate,
    service: LancamentoServiceDep,
    usuario: UsuarioAtual,
) -> LancamentoOut:
    return LancamentoOut.from_lancamento(
        service.atualizar(id_lancamento, dados, usuario)
    )


@router.delete("/{id_lancamento}", status_code=204)
def excluir_lancamento(
    id_lancamento: int,
    service: LancamentoServiceDep,
    usuario: UsuarioAtual,
) -> Response:
    service.excluir(id_lancamento, usuario)
    return Response(status_code=204)
