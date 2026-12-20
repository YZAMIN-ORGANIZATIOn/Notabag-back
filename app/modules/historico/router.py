from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.modules.historico.schemas import HistoricoOut
from app.modules.historico.service import HistoricoService
from app.shared.dependencies import get_db

router = APIRouter(prefix="/historico", tags=["historico"])


def get_historico_service(
    db: Annotated[Session, Depends(get_db)],
) -> HistoricoService:
    return HistoricoService(db)


HistoricoServiceDep = Annotated[HistoricoService, Depends(get_historico_service)]


@router.get("", response_model=HistoricoOut)
def listar_historico(
    service: HistoricoServiceDep,
    mes: Annotated[int | None, Query()] = None,
    ano: Annotated[int | None, Query()] = None,
    id_loja: Annotated[str | None, Query()] = None,
    page: Annotated[int, Query()] = 1,
    page_size: Annotated[int, Query()] = 20,
) -> HistoricoOut:
    return service.listar(
        mes=mes,
        ano=ano,
        id_loja=id_loja,
        page=page,
        page_size=page_size,
    )
