from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.lancamento import Lancamento


class LancamentoRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add(self, lancamento: Lancamento) -> Lancamento:
        self.db.add(lancamento)
        self.db.flush()
        return lancamento

    def get_by_id(self, id_lancamento: int) -> Lancamento | None:
        return self.db.get(Lancamento, id_lancamento)

    def buscar_sobreposto(
        self,
        id_loja: str,
        nota_inicial: int,
        nota_final: int,
        ignorar_id: int | None = None,
    ) -> Lancamento | None:
        consulta = select(Lancamento).where(
            Lancamento.codigo_filial == id_loja,
            Lancamento.excluido.is_(False),
            Lancamento.nota_inicial <= nota_final,
            Lancamento.nota_final >= nota_inicial,
        )
        if ignorar_id is not None:
            consulta = consulta.where(Lancamento.id_lancamento != ignorar_id)
        return self.db.scalar(consulta)
