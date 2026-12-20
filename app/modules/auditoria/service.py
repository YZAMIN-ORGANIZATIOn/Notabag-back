from sqlalchemy.orm import Session

from app.db.models.alteracao import Alteracao
from app.db.models.alteracao_campo import AlteracaoCampo
from app.modules.auditoria.repository import AuditoriaRepository
from app.modules.auditoria.schemas import AlteracaoCampoOut, AlteracaoOut

LIMITE_TEXTO = 60


def _como_texto(valor: object) -> str | None:
    if valor is None:
        return None
    texto = str(valor)
    if texto == "":
        return None
    return texto[:LIMITE_TEXTO]


class AuditoriaService:
    def registrar(
        self,
        db: Session,
        id_lancamento: int,
        id_usuario: int,
        acao: str,
        mudancas: dict[str, tuple[object, object]],
    ) -> Alteracao:
        repository = AuditoriaRepository(db)
        alteracao = repository.add_alteracao(
            Alteracao(
                id_lancamento=id_lancamento,
                id_usuario=id_usuario,
                acao=acao,
            )
        )
        for campo, (antes, depois) in mudancas.items():
            repository.add_campo(
                AlteracaoCampo(
                    id_alteracao=alteracao.id_alteracao,
                    campo=campo,
                    valor_anterior=_como_texto(antes),
                    valor_novo=_como_texto(depois),
                )
            )
        return alteracao

    def listar(self, db: Session, id_lancamento: int) -> list[AlteracaoOut]:
        repository = AuditoriaRepository(db)
        resultado: list[AlteracaoOut] = []
        for alteracao, nome_usuario in repository.listar_por_lancamento(id_lancamento):
            campos = [
                AlteracaoCampoOut(
                    campo=campo.campo,
                    valor_anterior=campo.valor_anterior,
                    valor_novo=campo.valor_novo,
                )
                for campo in repository.listar_campos(alteracao.id_alteracao)
            ]
            resultado.append(
                AlteracaoOut(
                    id_alteracao=alteracao.id_alteracao,
                    acao=alteracao.acao,
                    data_hora=alteracao.data_hora,
                    nome_usuario=nome_usuario,
                    campos=campos,
                )
            )
        return resultado
