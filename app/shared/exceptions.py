class AppError(Exception):
    status_code = 400

    def __init__(self, detail: str = "Erro na aplicação") -> None:
        self.detail = detail
        super().__init__(detail)


class NotFoundError(AppError):
    status_code = 404

    def __init__(self, detail: str = "Recurso não encontrado") -> None:
        super().__init__(detail)


class ConflictError(AppError):
    status_code = 409

    def __init__(self, detail: str = "Conflito") -> None:
        super().__init__(detail)


class BusinessRuleError(AppError):
    status_code = 422

    def __init__(self, detail: str = "Regra de negócio violada") -> None:
        super().__init__(detail)
