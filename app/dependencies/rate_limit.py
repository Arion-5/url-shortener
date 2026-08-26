from fastapi import Request, HTTPException
import redis.asyncio as redis
from app.config import settings

redis_client = redis.from_url(settings.redis_url)


class RateLimiter:
    """Класс для rate limiting"""
    
    def __init__(self, max_requests: int = 10, window: int = 60):
        self.max_requests = max_requests
        self.window = window
    
    async def __call__(self, request: Request):
        """
        Вызывается как зависимость FastAPI.
        
        Args:
            request: HTTP запрос (автоматически внедряется FastAPI)
        """
        client_ip = request.client.host if request.client else "unknown"
        key = f"rate_limit:{client_ip}"
        
        try:
            current = await redis_client.incr(key)
            
            if current == 1:
                await redis_client.expire(key, self.window)
            
            if current > self.max_requests:
                raise HTTPException(
                    status_code=429,
                    detail="Too many requests. Please try again later."
                )
        except redis.exceptions.RedisError:
            # Если Redis недоступен, пропускаем rate limiting
            pass


# Создаем экземпляр для использования как зависимости
rate_limit = RateLimiter()