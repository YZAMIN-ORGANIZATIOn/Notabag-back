from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.modules.lojas.schemas import LojaCreate, LojaOut, LojaUpdate
from app.modules.lojas.service import LojaService
from app.shared.dependencies import get_db

router = APIRouter(prefix="/lojas", tags=["lojas"])


def get_loja_service(db: Annotated[Session, Depends(get_db)]) -> LojaService:
    return LojaService(db)


LojaServiceDep = Annotated[LojaService, Depends(get_loja_service)]


@router.get("", response_model=list[LojaOut])
def listar_lojas(
    service: LojaServiceDep,
    ativas: Annotated[bool | None, Query()] = None,
) -> list[LojaOut]:
    return [LojaOut.from_filial(loja) for loja in service.listar(ativas)]


@router.get("/{loja_id}", response_model=LojaOut)
def obter_loja(loja_id: str, service: LojaServiceDep) -> LojaOut:
    return LojaOut.from_filial(service.obter(loja_id))


@router.post("", response_model=LojaOut, status_code=201)
def criar_loja(dados: LojaCreate, service: LojaServiceDep) -> LojaOut:
    return LojaOut.from_filial(service.criar(dados))


@router.patch("/{loja_id}", response_model=LojaOut)
def atualizar_loja(loja_id: str, dados: LojaUpdate, service: LojaServiceDep) -> LojaOut:
    return LojaOut.from_filial(service.atualizar(loja_id, dados))
