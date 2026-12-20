from sqlalchemy.orm import Session

from app.db.models.lancamento import Lancamento
from app.db.models.usuario import Usuario
from app.modules.lancamentos.repository import LancamentoRepository
from app.modules.lancamentos.schemas import LancamentoCreate
from app.modules.lojas.repository import LojaRepository
from app.shared.exceptions import BusinessRuleError, NotFoundError

LOJA_NAO_ENCONTRADA = "Loja não encontrada."
LOJA_INATIVA = "A loja está inativa."
FILIAL_NAO_CADASTRADA = "A filial informada não está cadastrada."


class LancamentoService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = LancamentoRepository(db)
        self.lojas = LojaRepository(db)

    def criar(self, dados: LancamentoCreate, usuario: Usuario) -> Lancamento:
        loja = self.lojas.get_by_id(dados.id_loja)
        if loja is None:
            raise NotFoundError(LOJA_NAO_ENCONTRADA)
        if not loja.ativa:
            raise BusinessRuleError(LOJA_INATIVA)

        filial = self.lojas.get_by_id(dados.filial)
        if filial is None:
            raise BusinessRuleError(FILIAL_NAO_CADASTRADA)

        lancamento = Lancamento(
            codigo_filial=dados.filial,
            data_devolucao=dados.data_devolucao,
            nota_inicial=dados.nota_inicial,
            nota_final=dados.nota_final,
            valor_total=dados.valor_total,
            id_usuario_cadastro=usuario.id_usuario,
        )
        self.repository.add(lancamento)
        self.db.commit()
        self.db.refresh(lancamento)
        return lancamento
