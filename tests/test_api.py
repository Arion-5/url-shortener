import pytest

pytestmark = pytest.mark.asyncio


async def test_health(client):
    """Тест health check"""
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


async def test_register(client):
    """Тест регистрации пользователя"""
    response = await client.post("/auth/register", json={
        "username": "ivan",
        "email": "ivan@test.com",
        "password": "secret123"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "ivan"
    assert "id" in data


async def test_register_duplicate_username(client):
    """Тест регистрации с дублирующимся username"""
    await client.post("/auth/register", json={
        "username": "dup",
        "email": "dup1@test.com",
        "password": "secret123"
    })
    
    response = await client.post("/auth/register", json={
        "username": "dup",
        "email": "dup2@test.com",
        "password": "secret123"
    })
    assert response.status_code == 400


async def test_login(client):
    """Тест входа в систему"""
    await client.post("/auth/register", json={
        "username": "loginuser",
        "email": "login@test.com",
        "password": "secret123"
    })
    
    response = await client.post("/auth/login", json={
        "username": "loginuser",
        "email": "login@test.com",
        "password": "secret123"
    })
    assert response.status_code == 200
    assert "access_token" in response.json()


async def test_create_link_anonymous(client):
    """Тест создания ссылки анонимным пользователем"""
    response = await client.post("/links", json={
        "original_url": "https://google.com"
    })
    
    assert response.status_code == 201, f"Response: {response.text}"
    data = response.json()
    assert "short_code" in data
    assert data["clicks"] == 0


async def test_create_link_authorized(client, auth_token):
    """Тест создания ссылки авторизованным пользователем"""
    response = await client.post("/links", json={
        "original_url": "https://youtube.com"
    }, headers={"Authorization": f"Bearer {auth_token}"})
    
    assert response.status_code == 201, f"Response: {response.text}"
    assert "short_code" in response.json()


async def test_redirect(client):
    """Тест перенаправления по короткой ссылке"""
    # Создаем ссылку
    response = await client.post("/links", json={
        "original_url": "https://example.com"
    })
    
    assert response.status_code == 201, f"Failed to create link: {response.text}"
    short_code = response.json()["short_code"]
    
    # Проверяем редирект (используем /r/{short_code})
    response = await client.get(f"/r/{short_code}", follow_redirects=False)
    assert response.status_code == 307
    assert response.headers["location"] == "https://example.com/"


async def test_get_link_stats(client):
    """Тест получения статистики по ссылке"""
    response = await client.post("/links", json={
        "original_url": "https://stats.com"
    })
    
    assert response.status_code == 201, f"Failed to create link: {response.text}"
    short_code = response.json()["short_code"]
    
    response = await client.get(f"/links/{short_code}")
    assert response.status_code == 200
    data = response.json()
    assert data["short_code"] == short_code
    assert data["clicks"] == 0


async def test_list_links_unauthorized(client):
    """Тест получения списка ссылок без авторизации"""
    response = await client.get("/links")
    assert response.status_code == 401


async def test_list_links_pagination(client, auth_token):
    """Тест пагинации списка ссылок"""
    # Создаем 2 ссылки
    for i in range(2):
        response = await client.post("/links", json={
            "original_url": f"https://site{i}.com"
        }, headers={"Authorization": f"Bearer {auth_token}"})
        
        assert response.status_code == 201, f"Failed to create link {i}: {response.text}"
    
    # Получаем список с limit=1
    response = await client.get(
        "/links?limit=1",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    
    # Проверяем структуру ответа
    if isinstance(data, dict):
        if "items" in data:
            data = data["items"]
        elif "links" in data:
            data = data["links"]
    
    assert len(data) == 1


async def test_delete_link(client, auth_token):
    """Тест удаления ссылки"""
    # Создаем ссылку
    response = await client.post("/links", json={
        "original_url": "https://delete.com"
    }, headers={"Authorization": f"Bearer {auth_token}"})
    
    assert response.status_code == 201, f"Failed to create link: {response.text}"
    short_code = response.json()["short_code"]
    
    # Удаляем ссылку
    response = await client.delete(
        f"/links/{short_code}",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    assert response.status_code == 204
    
    # Проверяем, что ссылка удалена
    response = await client.get(f"/links/{short_code}")
    assert response.status_code == 404