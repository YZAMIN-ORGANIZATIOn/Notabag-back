from datetime import datetime

from pydantic import BaseModel


class AlteracaoCampoOut(BaseModel):
    campo: str
    valor_anterior: str | None
    valor_novo: str | None


class AlteracaoOut(BaseModel):
    id_alteracao: int
    acao: str
    data_hora: datetime
    nome_usuario: str
    campos: list[AlteracaoCampoOut]
