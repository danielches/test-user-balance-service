from concurrent import futures

import grpc
from sqlalchemy.ext.asyncio import async_session

from app.internal.config import settings
from app.services.balance import BalanceService
from app import balance_pb2, balance_pb2_grpc

class BalanceServicer(balance_pb2_grpc.BalanceServiceServicer):
    async def UpdateBalance(self, request, context):
        async with async_session() as session:
            service = BalanceService(session)
            try:
                result = await service.update_balance(
                    request.user_id,
                    request.current_delta,
                    request.max_delta,
                )
                return balance_pb2.BalanceResponse(
                    user_id=result["user_id"],
                    current_balance=result["current_balance"],
                    max_balance=result["max_balance"],
                )
            except Exception as e:
                context.abort(context.StatusCode.INTERNAL, str(e))

    async def StartTransaction(self, request, context):
        async with async_session() as session:
            service = BalanceService(session)
            try:
                result = await service.create_transaction(
                    request.user_id,
                    request.amount,
                    request.service_token,
                    request.timeout,
                )
                return balance_pb2.TransactionResponce(
                    transaction_id=result["transaction_id"],
                    user_id=result["user_id"],
                    amount=result["amount"],
                    expires_at=result["expires_at"],
                )
            except Exception as e:
                context.abort(context.StatusCode.INTERNAL, str(e))

    async def CommitTransaction(self, request, context):
        async with async_session() as session:
            service = BalanceService(session)
            try:
                await service.commit_transaction(request.transaction_id)
                return balance_pb2.TransactionStatusResponse(
                    status="COMMITTED"
                )
            except Exception as e:
                context.abort(grpc.StatusCode.INTERNAL, str(e))

    async def CancelTransaction(self, request, context):
        async with async_session() as session:
            service = BalanceService(session)
            try:
                await service.cancel_transaction(request.transaction_id)
                return balance_pb2.TransactionStatusResponse(
                    status="ROLLED_BACK"
                )
            except Exception as e:
                context.abort(grpc.StatusCode.INTERNAL, str(e))

def serve():
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=10))
    balance_pb2_grpc.add_BalanceServiceServicer_to_server(
        BalanceServicer(), server
    )
    server.add_insecure_port(f'[::]:{settings.GRPC_PORT}')
    server.start()
    server.wait_for_termination()