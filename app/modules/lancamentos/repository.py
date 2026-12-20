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
