from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models.filial import Filial
from app.modules.lojas.repository import LojaRepository
from app.modules.lojas.schemas import LojaCreate, LojaUpdate
from app.shared.exceptions import ConflictError, NotFoundError

LOJA_NAO_ENCONTRADA = "Loja não encontrada."
NOME_DUPLICADO = "Já existe uma loja com esse nome"
FILIAL_DUPLICADA = "Já existe uma loja com essa filial."


class LojaService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = LojaRepository(db)

    def listar(self, ativas: bool | None = None) -> list[Filial]:
        return self.repository.listar(ativas)

    def obter(self, loja_id: str) -> Filial:
        loja = self.repository.get_by_id(loja_id)
        if loja is None:
            raise NotFoundError(LOJA_NAO_ENCONTRADA)
        return loja

    def criar(self, dados: LojaCreate) -> Filial:
        self._garantir_nome_livre(dados.nome)
        self._garantir_filial_livre(dados.filial)
        loja = Filial(codigo=dados.filial, nome=dados.nome, ativa=dados.ativa)
        try:
            self.repository.add(loja)
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise self._conflito_de_integridade(exc) from exc
        self.db.refresh(loja)
        return loja

    def atualizar(self, loja_id: str, dados: LojaUpdate) -> Filial:
        loja = self.obter(loja_id)
        if dados.nome is not None:
            self._garantir_nome_livre(dados.nome, ignorar_id=loja.codigo)
            loja.nome = dados.nome
        if dados.filial is not None:
            self._garantir_filial_livre(dados.filial, ignorar_id=loja.codigo)
            loja.codigo = dados.filial
        if dados.ativa is not None:
            loja.ativa = dados.ativa
        try:
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise self._conflito_de_integridade(exc) from exc
        self.db.refresh(loja)
        return loja

    def _garantir_nome_livre(self, nome: str, ignorar_id: str | None = None) -> None:
        existente = self.repository.get_by_nome(nome)
        if existente is not None and existente.codigo != ignorar_id:
            raise ConflictError(NOME_DUPLICADO)

    def _garantir_filial_livre(
        self, filial: str, ignorar_id: str | None = None
    ) -> None:
        existente = self.repository.get_by_id(filial)
        if existente is not None and existente.codigo != ignorar_id:
            raise ConflictError(FILIAL_DUPLICADA)

    def _conflito_de_integridade(self, exc: IntegrityError) -> ConflictError:
        detalhe = str(exc.orig) if exc.orig is not None else str(exc)
        if "uq_filial_nome" in detalhe:
            return ConflictError(NOME_DUPLICADO)
        return ConflictError(FILIAL_DUPLICADA)
