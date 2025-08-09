from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    POSTGRES_USER: str = 'postgres'
    POSTGRES_PASSWORD: str = 'postgres'
    POSTGRES_HOST: str = 'db'
    POSTGRES_PORT: str = 5432
    POSTGRES_DB: str = 'balance_db'
    GRPS_PORT: str = 50051
    HTTP_PORT: int = 8080
    API_KEY: str = "secure_api_key"
    TRANSACTION_TIMEOUT: int = 3600
    SQLALCHEMY_DATABASE_URI: str = f"postgresql+asyncpg://{POSTGRES_USER}:{POSTGRES_PASSWORD}@{POSTGRES_HOST}:{POSTGRES_PORT}/{POSTGRES_DB}"

    class Config:
        env_file = '.env'

settings = Settings()