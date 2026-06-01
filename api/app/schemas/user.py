from typing import Literal

from pydantic import BaseModel, Field


class UserResponse(BaseModel):
    """Prikaz korisnika u admin panelu."""

    id: int
    email: str
    role: str
    is_active: bool

    model_config = {"from_attributes": True}


class UserCreate(BaseModel):
    """Tijelo POST /users — admin kreira novi račun."""

    email: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=8, max_length=128)
    role: Literal["admin", "user"] = "user"


class UserUpdate(BaseModel):
    """Tijelo PATCH /users/{id} — djelomična izmjena."""

    role: Literal["admin", "user"] | None = None
    is_active: bool | None = None
