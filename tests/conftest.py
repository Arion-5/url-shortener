import pytest_asyncio
import asyncio
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from sqlalchemy.pool import NullPool

from app.main import app
from app.database import Base, get_db
from app.dependencies.rate_limit import rate_limit
from app.dependencies.auth import get_currect_user

# Используем PostgreSQL для тестов
TEST_DATABASE_URL = "postgresql+asyncpg://postgres:123@localhost:5433/shortener_test"

test_engine = create_async_engine(
    TEST_DATABASE_URL,
    echo=False,
    poolclass=NullPool
)
test_async_session = async_sessionmaker(test_engine, expire_on_commit=False)


async def override_get_db():
    """Переопределение зависимости БД для тестов"""
    async with test_async_session() as session:
        yield session


async def override_rate_limit(max_requests: int = 10, window: int = 60):
    """Отключаем rate limiting для тестов"""
    return None


# Переопределяем зависимости
app.dependency_overrides[get_db] = override_get_db
app.dependency_overrides[rate_limit] = override_rate_limit
# НЕ переопределяем get_currect_user, чтобы авторизация работала


@pytest_asyncio.fixture(scope="session")
def event_loop():
    """Create an instance of the default event loop for each test session."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


@pytest_asyncio.fixture(autouse=True)
async def setup_database():
    """Создаем и удаляем таблицы для каждого теста"""
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
        await conn.run_sync(Base.metadata.create_all)
    
    yield
    
    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)


@pytest_asyncio.fixture
async def client():
    """Создаем тестовый клиент"""
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


@pytest_asyncio.fixture
async def auth_token(client):
    """Фикстура для получения токена авторизации"""
    # Регистрируем пользователя
    response = await client.post("/auth/register", json={
        "username": "testuser",
        "email": "test@test.com",
        "password": "testpass123"
    })
    print(f"Register status: {response.status_code}")
    print(f"Register response: {response.text}")
    
    # Логинимся
    response = await client.post("/auth/login", json={
        "username": "testuser",
        "email": "test@test.com",
        "password": "testpass123"
    })
    print(f"Login status: {response.status_code}")
    print(f"Login response: {response.text}")
    
    return response.json()["access_token"]