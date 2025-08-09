from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from app.internal.auth import AuthService
from app.db.session import get_db
from app.services.balance import BalanceService
from app.internal.exceptions import handle_service_errors

router = APIRouter()

@router.post("/balance/{user_id}", dependencies=[Depends(AuthService.verify_api_key)])
@handle_service_errors
async def update_balance(
    user_id: int,
    current_delta: float = 0,
    max_delta: float = 0,
    db: AsyncSession = Depends(get_db)
):
    service = BalanceService(db)
    return await service.update_balance(user_id, current_delta, max_delta)

@router.post("/transactions", dependencies=[Depends(AuthService.verify_api_key)])
@handle_service_errors
async def create_transaction(
    user_id: int,
    amount: float,
    service_token: str,
    timeout: int = 3600,
    db: AsyncSession = Depends(get_db)
):
    service = BalanceService(db)
    return await service.create_transaction(
        user_id, amount, service_token, timeout
    )

@router.post("/transactions/{transaction_id}/commit", dependencies=[Depends(AuthService.verify_api_key)])
@handle_service_errors
async def commit_transaction(
    transaction_id: str,
    db: AsyncSession = Depends(get_db)
):
    service = BalanceService(db)
    return await service.commit_transaction(transaction_id)

@router.post("/transactions/{transaction_id}/cancel", dependencies=[Depends(AuthService.verify_api_key)])
@handle_service_errors
async def cancel_transaction(
    transaction_id: str,
    db: AsyncSession = Depends(get_db)
):
    service = BalanceService(db)
    return await service.cancel_transaction(transaction_id)