import grpc
from fastapi import Header, HTTPException, status
from app.internal.config import settings
from grpc import ServicerContext

class AuthService:
    @staticmethod
    def verify_api_key(api_key: str = Header(..., alias="X-API-Key")):
        if api_key != settings.API_KEY:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Invalid API key",
            )
        return True

    @staticmethod
    def grpc_auth_interceptor(context: ServicerContext):
        metadata = dict(context.invocation_metadata())
        api_key = metadata.get("x-api-key")
        if api_key != settings.API_KEY:
            context.abort(
                code=grpc.StatusCode.PERMISSION_DENIED,
                details="Invalid API key",
            )
