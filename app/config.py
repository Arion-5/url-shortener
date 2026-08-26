from pydantic_settings import BaseSettings

class Settings(BaseSettings):

    app_name: str = "URL Shortener"
    database_url: str = "postgresql+asyncpg://postgres:123@localhost:5433/shortener"
    redis_url: str = "redis://localhost:6379/0"
    secret_key: str = "secret-key-maboy"
    algoritm: str = "HS256"
    access_token_expire_minutes: int = 60

    class Config:
        env_file: str = ".env"

settings = Settings()
