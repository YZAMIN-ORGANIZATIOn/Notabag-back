# Sistema de Controle de Devoluções

Monólito modular em FastAPI. Esta base sobe a API, lê a configuração do ambiente e conecta num PostgreSQL 16.

## Requisitos

- Docker e Docker Compose
- Python 3.12, se for rodar a API fora do container

## Subir a stack

```bash
docker compose up --build
```

- API: http://localhost:8000
- Saúde: http://localhost:8000/health → `{"status":"ok"}`
- Documentação: http://localhost:8000/docs
- Postgres: `localhost:5432` (banco `devolucoes`)

O container da API executa `alembic upgrade head` antes do Uvicorn. O Postgres só libera a API depois do healthcheck.

## Configuração

Copie o exemplo e ajuste se for rodar a API na máquina, fora do Compose:

```bash
cp .env.example .env
```

| Variável | Função | Padrão |
| --- | --- | --- |
| `PROJECT_NAME` | Título da API e do `/docs` | Sistema de Controle de Devoluções |
| `API_PREFIX` | Prefixo das rotas de negócio | `/api/v1` |
| `DATABASE_URL` | Conexão SQLAlchemy (driver `psycopg`) | ver `.env.example` |

O arquivo `.env` fica de fora do Git. Não coloque senha de produção no repositório: o Compose usa só credenciais locais de desenvolvimento.

## Layout

```text
app/
  main.py                 # app, /health e handler de erros
  core/config.py          # Settings
  db/base.py              # DeclarativeBase
  db/session.py           # engine, SessionLocal, get_db
  shared/exceptions.py    # AppError, NotFound, Conflict, BusinessRule
  shared/dependencies.py  # get_db para os routers
  modules/
    usuarios/
    lojas/
    lancamentos/
    historico/
    auditoria/
```

Erros de aplicação respondem `{"detail": "..."}` com 404 (`NotFoundError`), 409 (`ConflictError`) ou 422 (`BusinessRuleError`).

## Testes

```bash
pip install -e ".[dev]"
pytest
```
