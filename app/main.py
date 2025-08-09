import asyncio
import threading
from contextlib import asynccontextmanager
import uvicorn
from fastapi import FastAPI
from app.api.rest import router as rest_router
from app.api.grpc_server import serve as grpc_serve
from app.internal.config import settings
from app.tasks.background import start_background_tasks


@asynccontextmanager
async def lifespan(app: FastAPI) -> None:

    # Запуск фоновых задач
    asyncio.create_task(start_background_tasks())

    # Запуск gRPC сервера в отдельном потоке
    grpc_thread = threading.Thread(target=grpc_serve, daemon=True)
    grpc_thread.start()

    yield

app = FastAPI(lifespan=lifespan)
app.include_router(rest_router)

if __name__ == "__main__":
    uvicorn.run(
        "main.app",
        host="0.0.0.0",
        port=settings.HTTP_PORT,
        reload=True,
    )