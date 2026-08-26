from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from fastapi import Query

from app.database import get_db
from app.schemas.link import LinkCreate, LinkResponse
from app.services import link_service
from app.dependencies.auth import get_currect_user
from app.dependencies.rate_limit import rate_limit


router = APIRouter(prefix="/links", tags=["links"])

@router.post(
    "",
    response_model=LinkResponse,
    status_code=status.HTTP_201_CREATED
)
async def create_link(
    link: LinkCreate,
    db: AsyncSession = Depends(get_db),
    user: dict | None = Depends(get_currect_user),
    _: None = Depends(rate_limit),
):
    """
    Создание короткой ссылки.
    
    Args:
        link: Данные для создания ссылки
        db: Сессия базы данных
        user: Текущий пользователь (если авторизован)
        _: Rate limiting зависимость
    """
    owner_id = user["id"] if user else None

    new_link = await link_service.create_link(
        db=db,
        original_url=str(link.original_url),
        owner_id=owner_id,
        custom_alias=link.custom_alias
    )


    print(f"\nDEBUG: Created link: {new_link}")
    print(f"DEBUG: Link ID: {new_link.id}")
    print(f"DEBUG: Short code: {new_link.short_code}")
    print(f"DEBUG: Original URL: {new_link.original_url}")
    
    return new_link


@router.get("", response_model=List[LinkResponse])
async def list_links(
    db: AsyncSession = Depends(get_db),
    user: dict | None = Depends(get_currect_user),
    skip: int = Query(0, ge=0, description="Сколько ссылок пропустить"),
    limit: int = Query(10, ge=1, le=100, description="Сколько ссылок вернуть"),
):
    """
    Получение списка ссылок пользователя.
    
    Args:
        db: Сессия базы данных
        user: Текущий пользователь
        skip: Количество ссылок для пропуска
        limit: Количество ссылок для возврата
    """
    if user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    
    links = await link_service.get_links_by_owner(
        db=db,
        owner_id=user["id"],
        skip=skip,
        limit=limit
    )
    return links


@router.get("/{short_code}", response_model=LinkResponse)
async def get_link_stats(
    short_code: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Получение статистики по ссылке.
    
    Args:
        short_code: Короткий код ссылки
        db: Сессия базы данных
    """
    # Исправлено: было GetLinkByCode, стало get_link_by_code
    link = await link_service.get_link_by_code(db, short_code)

    if not link:
        raise HTTPException(status_code=404, detail="Link not found")

    return link


@router.delete("/{short_code}", status_code=status.HTTP_204_NO_CONTENT)
async def DeleteLink(
    short_code: str,
    db: AsyncSession = Depends(get_db),
    user: dict | None = Depends(get_currect_user),
):
    """
    Удаление ссылки.
    
    Args:
        short_code: Короткий код ссылки
        db: Сессия базы данных
        user: Текущий пользователь
    """
    if user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")

    # Исправлено: было get_links_by_code, стало get_link_by_code
    link = await link_service.get_link_by_code(db, short_code)

    if not link:
        raise HTTPException(status_code=404, detail="Link not found")

    if link.owner_id != user["id"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only delete your own links"
        )

    await link_service.delete_link(db, link)
    return None