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
- Front em desenvolvimento: http://localhost:4200 (depois de `npm start` em `frontend/`)
- Front em produção: http://localhost:8000/#/cadastrar (depois de `npm run build` em `frontend/`)

O container da API executa `alembic upgrade head` antes do Uvicorn. O Postgres só libera a API depois do healthcheck.

O módulo de histórico consulta a view `vw_historico`. Essa view precisa existir no banco: ela é criada pela migration do Alembic. Sem `alembic upgrade head`, `GET /api/v1/historico` não funciona.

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

Os testes rodam contra um PostgreSQL 16 de verdade, em porta separada (`5433`), porque `EXCLUDE`, `int4range` e `CHECK` com regex não existem no SQLite.

Suba o banco de teste (não usa o Postgres de desenvolvimento da porta `5432`):

```bash
docker compose -f docker-compose.test.yml up -d
```

Instale as dependências e rode o pytest. No início da sessão o Alembic aplica as migrations nesse banco; cada teste usa uma transação com rollback no final.

```bash
pip install -e ".[dev]"
pytest
```

A conexão de teste está em `.env.test` (`localhost:5433`, banco `devolucoes_test`). Para encerrar:

```bash
docker compose -f docker-compose.test.yml down
```
