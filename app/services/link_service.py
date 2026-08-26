import random
import string
from fastapi import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.link import Link


def generate_short_code(length: int = 6) -> str:
    
    alphabet = string.ascii_letters + string.digits
    return "".join(random.choices(alphabet, k=length))


async def create_link(
    db: AsyncSession,
    original_url: str,
    owner_id: int = None,
    custom_alias: str = None
) -> Link:

    
    if custom_alias:
        short_code = custom_alias

        result = await db.execute(
            select(Link).where(Link.short_code == short_code)
        )
        if result.scalar_one_or_none() is not None:
            raise HTTPException(
                status_code=400,
                detail="Short code or alias already taken"
            )
    else:
        
        for _ in range(10):
            short_code = generate_short_code()
            result = await db.execute(
                select(Link).where(Link.short_code == short_code)
            )
            if result.scalar_one_or_none() is None:
                break
        else:
            raise HTTPException(
                status_code=500,
                detail="Could not generate unique short code"
            )
    
    
    
    link = Link(
        original_url=original_url,
        short_code=short_code,
        owner_id=owner_id,
        custom_alias=custom_alias,
    )
    
    db.add(link)
    await db.commit()
    await db.refresh(link)
    
    return link


async def get_link_by_code(db: AsyncSession, short_code: str) -> Link | None:
    
    result = await db.execute(
        select(Link).where(Link.short_code == short_code)
    )
    link = result.scalar_one_or_none()
    
    print(f"DEBUG get_link_by_code: found={link}")
    
    return link


async def increment_clicks(db: AsyncSession, link: Link) -> None:
    
    link.clicks += 1
    await db.commit()
    await db.refresh(link)


async def get_links_by_owner(
    db: AsyncSession,
    owner_id: int,
    skip: int = 0,
    limit: int = 10
) -> list[Link]:
    
    result = await db.execute(
        select(Link)
        .where(Link.owner_id == owner_id)
        .order_by(desc(Link.created_at))
        .offset(skip)
        .limit(limit)
    )
    return list(result.scalars().all())


async def delete_link(db: AsyncSession, link: Link) -> None:
    
    await db.delete(link)
    await db.commit()