from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.filial import Filial


class LojaRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def listar(self, ativas: bool | None = None) -> list[Filial]:
        consulta = select(Filial).order_by(Filial.nome)
        if ativas is not None:
            consulta = consulta.where(Filial.ativa.is_(ativas))
        return list(self.db.scalars(consulta))

    def get_by_id(self, loja_id: str) -> Filial | None:
        return self.db.get(Filial, loja_id)

    def get_by_nome(self, nome: str) -> Filial | None:
        return self.db.scalar(select(Filial).where(Filial.nome == nome))

    def add(self, loja: Filial) -> Filial:
        self.db.add(loja)
        self.db.flush()
        return loja
