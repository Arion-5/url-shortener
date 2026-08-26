from datetime import datetime
from typing import Optional
from pydantic import BaseModel, HttpUrl, Field


class LinkCreate(BaseModel):
    original_url: HttpUrl
    custom_alias: Optional[str] = Field(None, min_length=3, max_length=20)
    expires_at: Optional[datetime] = None


class LinkResponse(BaseModel):
    id: int
    original_url: str
    short_code: str
    created_at: datetime
    clicks: int

    class Config:
        from_attributes = True


class LinkRedirect(BaseModel):
    original_url: str