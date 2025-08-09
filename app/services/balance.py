import uuid

from sqlalchemy.ext.asyncio import AsyncSession
from app.db.repository import BalanceRepository
from app.internal.exceptions import ServiceException


class BalanceService:
    def __init__(self, session: AsyncSession):
        self.repo = BalanceRepository(session)

    async def update_balance(
            self,
            user_id: int,
            current_delta: float = 0,
            max_delta: float = 0
    ) -> dict:
        try:
            balance = await self.repo.update_balance(
                user_id,
                current_delta,
                max_delta
            )
            return {
                "user_id": user_id,
                "current_balance": float(balance.current_balance),
                "max_balance": float(balance.max_balance)
            }
        except ServiceException as e:
            raise e
        except Exception as e:
            raise ServiceException(f"Balance update failed: {str(e)}")

    async def create_transaction(
        self,
        user_id: int,
        amount: float,
        service_token: str,
        timeout: int = 3600
    )  -> dict:
        try:
            tx = await self.repo.create_transaction(
                user_id,
                amount,
                service_token,
                timeout
            )
            return {
                "transaction_id": str(tx.transaction_id),
                "user_id": user_id,
                "amount": float(amount),
                "expires_at": tx.expires_at.isoformat()
            }
        except ServiceException as e:
            raise e
        except Exception as e:
            raise ServiceException(f"Transaction creation failed: {str(e)}")

    async def commit_transaction(self, transaction_id: str) -> dict:
        try:
            await self.repo.commit_transaction(uuid.UUID(transaction_id))
            return {"status": "COMMITTED"}
        except ServiceException as e:
            raise e
        except Exception as e:
            raise ServiceException(f"Commit failed: {str(e)}")

    async def cancel_transaction(self, transaction_id: str) -> dict:
        try:
            await self.repo.cancel_transaction(uuid.UUID(transaction_id))
            return {"status": "ROLLED_BACK"}
        except ServiceException as e:
            raise e
        except Exception as e:
            raise ServiceException(f"Cancel failed: {str(e)}")