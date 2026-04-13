# =============================================================
#           Kreiranje i dekodiranje JWT tokena
# =============================================================
# Access token: kratkotrajan (15 min), koristi se za autorizaciju.
# Refresh token: dugotrajan (7 dana), koristi se za obnavljanje
# sesije bez ponovnog logina
#
# Claims (payload):
#   sub      — user ID (string po JWT konvenciji)
#   role     — "admin" ili "user"
#   type     — "access" ili "refresh"
#   exp      — istek tokena (automatski, iz timedelta)
#   iss      — issuer (tko je izdao token)
# =============================================================

from datetime import datetime, timedelta, timezone

from jose import JWTError, jwt

from app.core.config import settings

ACCESS_TOKEN_EXPIRE_MINUTES = 15
REFRESH_TOKEN_EXPIRE_DAYS = 7
ALGORITHM = "HS256"


def create_access_token(user_id: int, role: str) -> str:
    """
    Kreiraj kratkotrajan access token (15 min)."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),  # JWT konvencija: sub claim je string
        "role": role,
        "type": "access",
        "iat": now,  # vrijeme izdavanja
        "exp": now + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES),
        "iss": settings.JWT_ISSUER,
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=ALGORITHM)


def create_refresh_token(user_id: int) -> str:
    """
    Kreiraj dugotrajan refresh token (7 dana)."""
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "type": "refresh",
        "iat": now,
        "exp": now + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS),
        "iss": settings.JWT_ISSUER,
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=ALGORITHM)


def decode_token(token: str) -> dict:
    """
    Dekodiraj i validiraj JWT token. Baca JWTError ako nije valjan.
    """
    try:
        return jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[ALGORITHM],
            issuer=settings.JWT_ISSUER,
        )
    except JWTError as e:
        # Proslijeđujemo grešku koju će deps.py uhvatiti i pretvoriti u 401
        raise JWTError(str(e)) from e
