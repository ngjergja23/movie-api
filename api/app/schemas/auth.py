# =============================================================
#           Pydantic scheme za autentikaciju
# =============================================================

from pydantic import BaseModel, Field


class LoginRequest(BaseModel):
    """Tijelo POST /auth/login requesta."""

    email: str = Field(min_length=1, max_length=255)
    password: str = Field(min_length=1)


class TokenResponse(BaseModel):
    """Odgovor s JWT tokenima nakon uspješnog logina ili refresha."""

    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class RefreshRequest(BaseModel):
    """Tijelo POST /auth/refresh requesta."""

    refresh_token: str


class UserResponse(BaseModel):
    """Prikaz trenutnog korisnika (GET /auth/me)."""

    id: int
    email: str
    role: str
    # is_active: bool

    model_config = {"from_attributes": True}
