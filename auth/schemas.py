from fastapi_users import schemas
import uuid
from pydantic import BaseModel
from typing import Optional
from uuid import UUID


class ResumeRead(BaseModel):
    id: UUID
    user_id: UUID
    filename: str
    raw_text: Optional[str]
    ai_suggestion: Optional[str]
    cover_letter: Optional[str]  

    class Config:
        orm_mode = True


class ResumeBase(BaseModel):
    filename: str
    raw_text: Optional[str]
    ai_suggestion: Optional[str]
    cover_letter: Optional[str]

class ResumeCreate(ResumeBase):
    pass

class ResumeRead(ResumeBase):
    id: UUID
    user_id: UUID

    class Config:
        orm_mode = True


class UserRead(schemas.BaseUser[uuid.UUID]):
    username: str | None = None

class UserCreate(schemas.BaseUserCreate):
    username: str | None = None

class UserUpdate(schemas.BaseUserUpdate):
    username: str | None = None

