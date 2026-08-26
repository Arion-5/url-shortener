from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime, timezone

from app.database import get_db
from app.services import link_service


router = APIRouter(prefix="/r", tags=["redirect"])

@router.get("/{short_code}")
async def redirect(
    short_code: str,
    db: AsyncSession = Depends(get_db),
):
    """
    Перенаправление по короткой ссылке.
    """
    print(f"\nDEBUG: Looking for short_code: '{short_code}'")
    
    link = await link_service.get_link_by_code(db, short_code)
    
    print(f"DEBUG: Found link: {link}")
    
    if not link:
        print(f"DEBUG: Link not found!")
        raise HTTPException(status_code=404, detail="Link not found")

    if link.expires_at and link.expires_at < datetime.now(timezone.utc):
        raise HTTPException(status_code=410, detail="Link expired")

    await link_service.increment_clicks(db, link)
    return RedirectResponse(url=link.original_url)