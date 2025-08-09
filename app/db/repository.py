from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.models import UserBalance, Transaction
from app.internal.exceptions import (
    InsufficientFundsError,
    StaleDataError,
    TransactionNotFoundError,
    TransactionExpiredError
)

import uuid
from datetime import datetime, timezone


class BalanceRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_user_balance(self, user_id: int) -> UserBalance:
        result = await self.session.execute(
            select(UserBalance)
            .where(UserBalance.user_id == user_id)
            .with_for_update()
        )
        balance = result.scalar_one_or_none()
        if not balance:
            balance = UserBalance(user_id=user_id)
            self.session.add(balance)
            await self.session.flush()
        return balance

    async def update_balance(self,
                             user_id: int,
                             current_delta: float = 0,
                             max_delta: float = 0,
                             ) -> UserBalance:
        balance = await self.get_user_balance(user_id)

        new_current = balance.current_balance + current_delta
        new_max = balance.max_balance + max_delta

        if new_current < 0:
            raise InsufficientFundsError("Current Balance cannot be negative")

        if new_current >  new_max:
            raise InsufficientFundsError("Current balance exceeds max limit")

        stmt = (
            update(UserBalance)
            .where(
                UserBalance.user_id == user_id,
                UserBalance.version_id == balance.version_id
            )
            .values(
                current_balance=new_current,
                max_balance=new_max,
                version_id=UserBalance.version_id + 1
            )
            .returning(UserBalance)
        )

        result = await self.session.execute(stmt)
        updated = result.scalar_one_or_none()

        if not updated:
            raise StaleDataError("Concurrent modification detected")

        return updated

    async def create_transaction(self,
                                 user_id: int,
                                 amount: float,
                                 service_token: str,
                                 timeout: int = 3600
                                 ) -> Transaction:
        async with self.session.begin_nested():
            balance = await self.get_user_balance(user_id)

            stmt = select(func.sum(Transaction.amount)).where(
                Transaction.user_id == user_id,
                Transaction.status == 'CREATED'
            )
            result = await self.session.execute(stmt)
            locked_amount = result.scalar() or 0

            available = balance.current_balance - locked_amount
            if amount > available:
                raise InsufficientFundsError(
                    f"Requested amount exceeds available balance. "
                    f"Available: {available}, Requested: {amount}"
                )

            transaction = Transaction(
                user_id=user_id,
                amount=amount,
                service_token=service_token,
                timeout=timeout,
            )

            self.session.add(transaction)
            await self.session.flush()
            return transaction

    async def get_transaction(self, transaction_id: uuid.UUID) -> Transaction:
        result = await self.session.execute(
            select(Transaction)
            .where(Transaction.transaction_id == transaction_id)
            .with_for_update()
        )
        transaction = result.scalar_one_or_none()

        if not transaction:
            raise TransactionNotFoundError(
                f"Transaction {transaction_id} not found"
            )

        return transaction

    async def cancel_transaction(self, transaction_id: uuid.UUID) -> None:
        transaction = await self.get_transaction(transaction_id)

        if transaction.status != 'CREATED':
            raise ValueError("Transaction cannot be canceled")

        transaction.status = 'ROLLED_BACK'
        await self.session.flush()

    async def commit_transaction(self, transaction_id: uuid.UUID) -> None:
        transaction = await self.get_transaction(transaction_id)

        if transaction.status != 'CREATED':
            raise ValueError("Transaction status is not CREATED")

        if datetime.now(timezone.utc) > transaction.expires_at:
            await self.cancel_transaction(transaction_id)
            raise TransactionExpiredError("Transaction expired")

        await self.update_balance(transaction.user_id,
                                  current_delta=-transaction.amount
                                 )

        transaction.status = 'COMMITTED'
        await self.session.flush()

    async def expire_old_transactions(self) -> None:
        stmt = select(Transaction).where(
            Transaction.status == 'CREATED',
            Transaction.expires_at < datetime.now(timezone.utc),
        )

        result = await self.session.execute(stmt)
        transactions = result.scalars().all()

        for tx in transactions:
            try:
                await self.cancel_transaction(tx.transaction_id)
            except Exception as e:
                pass