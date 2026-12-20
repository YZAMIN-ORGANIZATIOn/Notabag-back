from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.core.config import get_settings
from app.modules.historico.router import router as historico_router
from app.modules.lancamentos.router import router as lancamentos_router
from app.modules.lojas.router import router as lojas_router
from app.shared.exceptions import AppError
from app.shared.validation import validation_error_handler


def create_app() -> FastAPI:
    settings = get_settings()
    app = FastAPI(title=settings.project_name)

    @app.exception_handler(AppError)
    async def app_error_handler(_request: Request, exc: AppError) -> JSONResponse:
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.detail})

    app.add_exception_handler(RequestValidationError, validation_error_handler)

    @app.get("/health", tags=["health"])
    def health() -> dict[str, str]:
        return {"status": "ok"}

    app.include_router(lojas_router, prefix=settings.api_prefix)
    app.include_router(lancamentos_router, prefix=settings.api_prefix)
    app.include_router(historico_router, prefix=settings.api_prefix)

    return app


app = create_app()
