from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models.alteracao import Alteracao
from app.db.models.alteracao_campo import AlteracaoCampo
from app.db.models.usuario import Usuario


class AuditoriaRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def add_alteracao(self, alteracao: Alteracao) -> Alteracao:
        self.db.add(alteracao)
        self.db.flush()
        return alteracao

    def add_campo(self, campo: AlteracaoCampo) -> AlteracaoCampo:
        self.db.add(campo)
        self.db.flush()
        return campo

    def listar_por_lancamento(self, id_lancamento: int) -> list[tuple[Alteracao, str]]:
        consulta = (
            select(Alteracao, Usuario.nome)
            .join(Usuario, Usuario.id_usuario == Alteracao.id_usuario)
            .where(Alteracao.id_lancamento == id_lancamento)
            .order_by(Alteracao.data_hora, Alteracao.id_alteracao)
        )
        return list(self.db.execute(consulta).all())

    def listar_campos(self, id_alteracao: int) -> list[AlteracaoCampo]:
        consulta = (
            select(AlteracaoCampo)
            .where(AlteracaoCampo.id_alteracao == id_alteracao)
            .order_by(AlteracaoCampo.campo)
        )
        return list(self.db.scalars(consulta))
