# Como contribuir

Este repositório é **público**. Não commite senha, token, chave, string de conexão real nem arquivo `.env`. Use só o `.env.example` como modelo.

## Fluxo de trabalho (GitHub Flow)

1. Atualize a `main`.
2. Crie um branch curto a partir da `main`.
3. Faça commits pequenos.
4. Abra um Pull Request para a `main`.
5. Espere o CI verde e **1 aprovação**.
6. Faça o merge. Não envie commit direto para a `main`.

## Nomes de branch

- `feature/` — funcionalidade nova
- `fix/` — correção de bug
- `chore/` — manutenção, CI, dependências
- `docs/` — documentação
- `hotfix/` — correção urgente em produção

## Commits

Use Conventional Commits:

- `feat:` nova funcionalidade
- `fix:` correção
- `docs:` documentação
- `refactor:` mudança interna sem alterar comportamento
- `test:` testes
- `chore:` manutenção

Exemplo: `feat: adiciona listagem de lojas`

## Ambiente local

Python 3.12 ou superior. O gerenciador de dependências é **pip** com `pyproject.toml`.

```bash
python -m venv .venv
```

No Windows:

```powershell
.\.venv\Scripts\Activate.ps1
```

No Linux ou macOS:

```bash
source .venv/bin/activate
```

Instale o projeto com as dependências de desenvolvimento:

```bash
pip install -e ".[dev]"
```

Copie o exemplo de ambiente se for rodar a API fora do Docker:

```bash
cp .env.example .env
```

## Rodar o projeto

Com Docker:

```bash
docker compose up --build
```

Sem Docker, depois de subir o PostgreSQL:

```bash
alembic upgrade head
uvicorn app.main:app --reload
```

## Testes e lint

Suba o PostgreSQL de teste na porta `5433` e rode a suíte:

```bash
docker compose -f docker-compose.test.yml up -d
pytest
ruff check .
ruff format --check .
```

Os testes usam o banco `devolucoes_test` descrito em `.env.test`. Nunca use credencial real.

## Pre-commit

```bash
pip install -e ".[dev]"
pre-commit install
```

Para rodar em todos os arquivos:

```bash
pre-commit run --all-files
```

## Pull Request

1. Faça push do branch.
2. Abra o PR contra a `main`.
3. Preencha o template: o que foi feito, o porquê (`Closes #issue`), como testar e o checklist.
4. Peça revisão. O `CODEOWNERS` chama o time `backend` para o código e o time `tech-leads` para arquivos em `.github/`.
5. O merge só acontece com **1 aprovação** e CI verde (`lint` e `test`).

## Versionamento

Usamos tags SemVer no formato `vX.Y.Z` e GitHub Releases com notas geradas automaticamente.
