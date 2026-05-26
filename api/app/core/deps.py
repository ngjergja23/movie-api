# =============================================================
#           Zajedničke FastAPI dependencije
# =============================================================
#
# posuđivanje baze get_db()
# i trenutnog korisnika get_current_user() iz bearer tokena
# i provjera uloge requires_role()


from typing import AsyncGenerator

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal
from app.core.errors import AppError
from app.core.jwt import decode_token
from app.models.user import User
from app.repositories import user_repo

_bearer_scheme = HTTPBearer(auto_error=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:

    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            # print(f"SQLAlchemy Error: {e}")
            await session.rollback()
            raise


async def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(_bearer_scheme),
    db: AsyncSession = Depends(get_db),
) -> User:
    """
    Glavni zaštitar: izvlači i validira korisnika iz JWT tokena.
    Koristi se u routerima kao: Depends(get_current_user)
    """
    # 1. Provjera je li token uopće poslan
    if credentials is None:
        raise AppError("invalid_credentials", "Token nije poslan", 401)

    try:
        # 2. Dekodiranje tokena (provjera potpisa i datuma isteka)
        payload = decode_token(credentials.credentials)
    except JWTError:
        raise AppError("token_expired", "Token je istekao ili nije valjan", 401)

    # 3. Provjera tipa tokena (mora biti access, ne refresh!)
    if payload.get("type") != "access":
        raise AppError("invalid_credentials", "Token nije access tipa", 401)

    # 4. Dohvaćanje korisnika iz baze pomoću ID-a iz tokena (sub)
    user = await user_repo.get_by_id(db, int(payload["sub"]))

    # 5. Provjera postoji li korisnik i je li aktivan
    if not user or not user.is_active:
        raise AppError(
            "invalid_credentials", "Korisnik ne postoji ili je deaktiviran", 401
        )

    return user


def requires_role(*allowed_roles: str):
    """
    Dependency generator koji provjerava ima li korisnik potrebnu ulogu.
    Koristi se kao Depends(requires_role("admin")) u endpointima.
    """

    async def checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise AppError("forbidden", "Nemate pravo pristupa ovom resursu", 403)
        return current_user

    return checker
