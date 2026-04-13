# =============================================================
#           Poslovna logika za autentikaciju
# =============================================================
# Ovaj sloj NE zna za HTTP — prima domenske objekte,
# vraća domenske objekte ili baca AppError.
# =============================================================

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import AppError
from app.core.jwt import create_access_token, create_refresh_token, decode_token
from app.core.security import verify_password
from app.models.user import User
from app.repositories import user_repo


async def authenticate_user(db: AsyncSession, email: str, password: str) -> User:
    """
    Provjerava vjerodajnice i vraća korisnika.

    Tijek:
      1. Dohvati korisnika preko repozitorija
      2. Provjeri postojanje i lozinku (bcrypt)
      3. Provjeri je li aktivan (ako postoji polje)
    """
    # Repository se brine o SQL upitu
    user = await user_repo.get_by_email(db, email)

    if not user or not verify_password(password, user.password_hash):
        raise AppError("invalid_credentials", "Neispravan email ili lozinka", 401)

    # Security modul (bcrypt) provjerava hash
    if not user.is_active:
        raise AppError("invalid_credentials", "Korisnik nije aktivan", 403)
    return user


def create_tokens(user: User) -> tuple[str, str]:
    """
    Prevara User objekt u par JWT tokena.
    Ovdje definiramo koji podaci (claims) ulaze u token.
    """
    access = create_access_token(user_id=user.id, role=user.role)
    refresh = create_refresh_token(user_id=user.id)

    return access, refresh


async def refresh_tokens(db: AsyncSession, refresh_token: str) -> tuple[str, str]:
    """
    Validira refresh token i izdaje nove tokene.
    Ovo omogućuje korisniku da ostane ulogiran bez ponovnog upisivanja lozinke.
    """
    try:
        payload = decode_token(refresh_token)

        if payload.get("type") != "refresh":
            raise AppError("invalid_token", "Dostavljeni token nije refresh tipa", 401)

        user_id = int(payload["sub"])
    except Exception:
        raise AppError("invalid_token", "Refresh token je nevažeći ili istekao", 401)

    # Ponovno koristimo repo da provjerimo postoji li korisnik i dalje
    user = await user_repo.get_by_id(db, user_id)

    if not user:
        raise AppError("user_not_found", "Korisnik više ne postoji u sustavu", 401)

    return create_tokens(user)
