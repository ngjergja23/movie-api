# =============================================================
#           Autentikacijski endpointi
# =============================================================

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.auth import LoginRequest, RefreshRequest, TokenResponse, UserResponse
from app.services import auth_service

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(body: LoginRequest, db: AsyncSession = Depends(get_db)):
    """
    Autenticira korisnika i vraća access i refresh tokene.
    """
    # 1. Provjera korisnika kroz servis (provjera lozinke i is_active statusa)
    user = await auth_service.authenticate_user(db, body.email, body.password)

    # 2. Generiranje tokena
    access, refresh = auth_service.create_tokens(user)

    # 3. Vraća TokenResponse objekt koji frontend očekuje
    return TokenResponse(access_token=access, refresh_token=refresh)


@router.post("/refresh", response_model=TokenResponse)
async def refresh(body: RefreshRequest, db: AsyncSession = Depends(get_db)):
    """
    Obnavlja access token koristeći valjan refresh token.
    Trebalo bi provjeriti is_active ako želimo spriječiti pristup ako je korisnik
    deaktiviran u međuvremenu, čak i ako mu je refresh token još valjan.
    """
    access, refresh_tok = await auth_service.refresh_tokens(db, body.refresh_token)
    return TokenResponse(access_token=access, refresh_token=refresh_tok)


@router.get("/me", response_model=UserResponse)
async def get_me(current_user: User = Depends(get_current_user)):
    """
    Vraća podatke o trenutno prijavljenom korisniku koristeći
    get_current_user dependency.
    """
    return current_user
