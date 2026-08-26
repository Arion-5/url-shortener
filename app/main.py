from fastapi import FastAPI
from app.routers import auth, links, redirect

app = FastAPI(
    title="URL Shortener",
    description="Сокращатель ссылок на FastApi",
    version="0.1.0",
)

# Сначала определяем health check
@app.get("/health")
async def health_check():
    return {"status": "ok"}

# Подключаем роутеры
app.include_router(auth.router)
app.include_router(links.router)
# Redirect router должен быть последним
app.include_router(redirect.router)