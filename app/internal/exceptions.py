from fastapi import HTTPException
from functools import wraps
from typing import Callable, Coroutine, Any

class ServiceException(Exception):
    """Базовый класс для всех исключений сервиса"""
    status_code: int = 500
    detail: str = "Internal server error"

    def __init__(self, detail: str = None, status_code: int = None):
        if detail:
            self.detail = detail
        if status_code:
            self.status_code = status_code
        super().__init__(self.detail)


class InsufficientFundsError(ServiceException):
    """Ошибка недостатка средств"""
    status_code = 400
    detail = "Insufficient funds"

    def __init__(self, detail: str = None):
        super().__init__(detail or self.detail, self.status_code)


class StaleDataError(ServiceException):
    """Ошибка конфликта версий данных"""
    status_code = 409
    detail = "Data version conflict detected"

    def __init__(self, detail: str = None):
        super().__init__(detail or self.detail, self.status_code)


class TransactionExpiredError(ServiceException):
    """Ошибка просроченной транзакции"""
    status_code = 410
    detail = "Transaction has expired"

    def __init__(self, detail: str = None):
        super().__init__(detail or self.detail, self.status_code)


class TransactionNotFoundError(ServiceException):
    """Ошибка транзакции не найдена"""
    status_code = 404
    detail = "Transaction not found"

    def __init__(self, transaction_id: str = None):
        detail = self.detail
        if transaction_id:
            detail = f"Transaction {transaction_id} not found"
        super().__init__(detail, self.status_code)


class AuthorizationError(ServiceException):
    """Ошибка авторизации"""
    status_code = 403
    detail = "Authorization failed"

    def __init__(self, detail: str = None):
        super().__init__(detail or self.detail, self.status_code)


class DatabaseError(ServiceException):
    """Ошибка работы с базой данных"""
    status_code = 503
    detail = "Database operation failed"

    def __init__(self, detail: str = None):
        super().__init__(detail or self.detail, self.status_code)

def handle_service_errors(func: Callable[..., Coroutine[Any, Any, Any]]):
    """Декоратор для преобразования ServiceException в HTTPException"""
    @wraps(func)
    async def wrapper(*args, **kwargs):
        try:
            return await func(*args, **kwargs)
        except ServiceException as e:
            raise HTTPException(
                status_code=e.status_code,
                detail=e.detail
            )
    return wrapper