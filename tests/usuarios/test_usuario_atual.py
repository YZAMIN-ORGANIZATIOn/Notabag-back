from pathlib import Path

from app.main import create_app
from app.modules.usuarios.schemas import UsuarioOut
from app.shared.dependencies import UsuarioAtual, get_db
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.orm import Session

SERVICE_PATH = (
    Path(__file__).resolve().parents[2] / "app" / "modules" / "usuarios" / "service.py"
)


def _inserir_usuario(
    session: Session,
    *,
    login: str,
    nome: str,
    perfil: str = "digitador",
    ativo: bool = True,
) -> None:
    session.execute(
        text(
            """
            INSERT INTO usuario (login, nome, perfil, ativo)
            VALUES (:login, :nome, :perfil, :ativo)
            """
        ),
        {"login": login, "nome": nome, "perfil": perfil, "ativo": ativo},
    )
    session.flush()


def _client_usuario_atual(db_session: Session) -> TestClient:
    application = create_app()

    @application.get("/_usuario_atual")
    def _usuario_atual(usuario: UsuarioAtual) -> UsuarioOut:
        return UsuarioOut.model_validate(usuario)

    def override_get_db():
        yield db_session

    application.dependency_overrides[get_db] = override_get_db
    return TestClient(application)


def test_sem_cabecalho_retorna_usuario_sistema(db_session: Session) -> None:
    _inserir_usuario(
        db_session,
        login="sistema",
        nome="Usuário do sistema",
        perfil="ti",
    )

    with _client_usuario_atual(db_session) as client:
        response = client.get("/_usuario_atual")

    assert response.status_code == 200
    assert response.json()["login"] == "sistema"
    assert response.json()["nome"] == "Usuário do sistema"


def test_cabecalho_x_usuario_retorna_login_existente(db_session: Session) -> None:
    _inserir_usuario(
        db_session,
        login="sistema",
        nome="Usuário do sistema",
        perfil="ti",
    )
    _inserir_usuario(
        db_session,
        login="maria",
        nome="Maria Silva",
        perfil="digitador",
    )

    with _client_usuario_atual(db_session) as client:
        response = client.get("/_usuario_atual", headers={"X-Usuario": "maria"})

    assert response.status_code == 200
    assert response.json()["login"] == "maria"
    assert response.json()["nome"] == "Maria Silva"


def test_login_inexistente_retorna_400(db_session: Session) -> None:
    _inserir_usuario(
        db_session,
        login="sistema",
        nome="Usuário do sistema",
        perfil="ti",
    )

    with _client_usuario_atual(db_session) as client:
        response = client.get("/_usuario_atual", headers={"X-Usuario": "naoexiste"})

    assert response.status_code == 400
    assert response.json() == {"detail": "Usuário não encontrado ou inativo"}


def test_login_inativo_retorna_400(db_session: Session) -> None:
    _inserir_usuario(
        db_session,
        login="sistema",
        nome="Usuário do sistema",
        perfil="ti",
    )
    _inserir_usuario(
        db_session,
        login="inativo",
        nome="Usuário inativo",
        ativo=False,
    )

    with _client_usuario_atual(db_session) as client:
        response = client.get("/_usuario_atual", headers={"X-Usuario": "inativo"})

    assert response.status_code == 400
    assert response.json() == {"detail": "Usuário não encontrado ou inativo"}


def test_service_nao_conhece_cabecalho() -> None:
    source = SERVICE_PATH.read_text(encoding="utf-8")
    assert "X-Usuario" not in source
    assert "x_usuario" not in source
    assert "Header" not in source
