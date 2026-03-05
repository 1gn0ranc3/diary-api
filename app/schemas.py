from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class EntryCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=255)  # example removed to avoid deprecation warnings
    content: str = Field(..., min_length=1)


class EntryUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=255)
    content: Optional[str] = Field(None, min_length=1)
    is_done: Optional[bool] = None


class EntryResponse(BaseModel):
    id: int
    title: str
    content: str
    is_done: bool
    created_at: datetime
    updated_at: datetime

    # Pydantic v2: allow creation from ORM-like objects
    model_config = {"from_attributes": True}
