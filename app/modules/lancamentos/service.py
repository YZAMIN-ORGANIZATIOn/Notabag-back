from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.db.models.filial import Filial
from app.db.models.lancamento import Lancamento
from app.db.models.usuario import Usuario
from app.modules.lancamentos.repository import LancamentoRepository
from app.modules.lancamentos.schemas import (
    ConferenciaOut,
    LancamentoConferir,
    LancamentoCreate,
    formatar_valor_br,
)
from app.modules.lojas.repository import LojaRepository
from app.shared.exceptions import (
    AppError,
    BusinessRuleError,
    ConflictError,
    NotFoundError,
)

LOJA_NAO_ENCONTRADA = "Loja não encontrada."
LOJA_INATIVA = "A loja está inativa."
FILIAL_NAO_CADASTRADA = "A filial informada não está cadastrada."
CONSTRAINT_SOBREPOSTO = "ex_lancamento_sobreposto"


def mensagem_sobreposto(
    nota_inicial: int, nota_final: int, existente: Lancamento
) -> str:
    data = existente.data_devolucao.strftime("%d/%m/%Y")
    return (
        f"As notas {nota_inicial} a {nota_final} já foram lançadas "
        f"para esta loja em {data} "
        f"(notas {existente.nota_inicial} a {existente.nota_final})."
    )


def _constraint_name(exc: IntegrityError) -> str:
    orig = getattr(exc, "orig", None)
    diag = getattr(orig, "diag", None)
    name = getattr(diag, "constraint_name", None)
    if name:
        return name
    return str(exc)


class LancamentoService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.repository = LancamentoRepository(db)
        self.lojas = LojaRepository(db)

    def criar(self, dados: LancamentoCreate, usuario: Usuario) -> Lancamento:
        self._validar_loja_e_filial(dados)
        self._recusar_se_sobreposto(dados)

        lancamento = Lancamento(
            codigo_filial=dados.filial,
            data_devolucao=dados.data_devolucao,
            nota_inicial=dados.nota_inicial,
            nota_final=dados.nota_final,
            valor_total=dados.valor_total,
            id_usuario_cadastro=usuario.id_usuario,
        )
        try:
            self.repository.add(lancamento)
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            if CONSTRAINT_SOBREPOSTO in _constraint_name(exc):
                raise self._conflito_sobreposto(dados) from exc
            raise
        self.db.refresh(lancamento)
        return lancamento

    def conferir(self, dados: LancamentoConferir) -> ConferenciaOut:
        erros: dict[str, str] = {}
        loja: Filial | None = None
        try:
            loja = self._validar_loja_e_filial(dados)
        except AppError as exc:
            campo = "filial" if exc.detail == FILIAL_NAO_CADASTRADA else "id_loja"
            erros[campo] = exc.detail

        try:
            self._recusar_se_sobreposto(dados, ignorar_id=dados.id_lancamento)
        except ConflictError as exc:
            erros["nota_inicial"] = exc.detail

        qtd_notas = dados.nota_final - dados.nota_inicial + 1
        if erros:
            return ConferenciaOut(ok=False, qtd_notas=qtd_notas, erros=erros)

        nome_loja = loja.nome if loja is not None and loja.nome else dados.id_loja
        frase = (
            f"loja {nome_loja}: notas {dados.nota_inicial} a {dados.nota_final} "
            f"({qtd_notas} notas), valor {formatar_valor_br(dados.valor_total)}"
        )
        return ConferenciaOut(ok=True, qtd_notas=qtd_notas, frase=frase, erros={})

    def _validar_loja_e_filial(self, dados: LancamentoCreate) -> Filial:
        loja = self.lojas.get_by_id(dados.id_loja)
        if loja is None:
            raise NotFoundError(LOJA_NAO_ENCONTRADA)
        if not loja.ativa:
            raise BusinessRuleError(LOJA_INATIVA)

        filial = self.lojas.get_by_id(dados.filial)
        if filial is None:
            raise BusinessRuleError(FILIAL_NAO_CADASTRADA)
        return loja

    def _recusar_se_sobreposto(
        self, dados: LancamentoCreate, ignorar_id: int | None = None
    ) -> None:
        existente = self.repository.buscar_sobreposto(
            dados.filial,
            dados.nota_inicial,
            dados.nota_final,
            ignorar_id=ignorar_id,
        )
        if existente is not None:
            raise ConflictError(
                mensagem_sobreposto(dados.nota_inicial, dados.nota_final, existente)
            )

    def _conflito_sobreposto(self, dados: LancamentoCreate) -> ConflictError:
        existente = self.repository.buscar_sobreposto(
            dados.filial, dados.nota_inicial, dados.nota_final
        )
        if existente is not None:
            return ConflictError(
                mensagem_sobreposto(dados.nota_inicial, dados.nota_final, existente)
            )
        return ConflictError(
            f"As notas {dados.nota_inicial} a {dados.nota_final} "
            "já foram lançadas para esta loja."
        )
