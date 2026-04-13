# =============================================================
#           Inicijalni podaci za razvoj i testiranje
# =============================================================
# Kreira nekoliko filmova
#
# Pokretanje (iz api/ direktorija):
#   python -m app.seed
#
# Zašto seed?
#   - Nakon "alembic upgrade head" imamo prazne tablice
#   - Za razvoj trebamo barem admin login i jedan klub
#   - Za testiranje auth/ownership logike (predavanje 3-4)
#
# Idempotentnost:
#   Skripta provjerava postoji li već zapis s istim emailom/imenom.
#   Ako postoji — preskače. Sigurno je pokrenuti višestruko.
#
# NAPOMENA: koristimo bcrypt direktno (ne passlib) jer passlib
#   ima problem kompatibilnosti s novijim bcrypt>=4.1.
#   Zajednički utility za password dolazi u predavanju 3.
# =============================================================
import asyncio
import logging

import bcrypt as _bcrypt
from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import AsyncSessionLocal, engine
from app.models.movie import Movie
from app.models.user import User

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# ---- Seed podaci ------------------------------------------------
INITIAL_USERS = [
    {"email": "admin@filmoteka.com", "password": "admin123", "role": "admin"},
    {"email": "pero@primjer.com", "password": "user123", "role": "user"},
]
INITIAL_MOVIES = [
    {
        "title": "Inception",
        "director": "Christopher Nolan",
        "year": 2010,
    },
    {
        "title": "The Matrix",
        "director": "Lana Wachowski",
        "year": 1999,
    },
    {
        "title": "Interstellar",
        "director": "Christopher Nolan",
        "year": 2014,
    },
]


def hash_password(plain_password: str) -> str:
    """Hashira lozinku koristeći bcrypt (bez passliba zbog kompatibilnosti)."""
    return _bcrypt.hashpw(plain_password.encode(), _bcrypt.gensalt()).decode()


async def _seed_movie(session: AsyncSession, data: dict):
    # Provjera po naslovu i godini
    stmt = select(Movie).where(
        and_(Movie.title == data["title"], Movie.year == data["year"])
    )
    result = await session.execute(stmt)
    if result.scalar_one_or_none() is None:
        movie = Movie(**data)  # Skraćeno: otpakira ključeve title, year, director
        session.add(movie)
        logger.info(f"Dodajemo film: {data['title']}")
    else:
        logger.info(f"Film već postoji - preskačem: {data['title']}")


async def _seed_user(session: AsyncSession, data: dict):
    # Provjera po emailu (jer je UNIQUE u modelu)
    result = await session.execute(select(User).where(User.email == data["email"]))
    if result.scalar_one_or_none() is None:
        user = User(
            email=data["email"],
            password_hash=hash_password(data["password"]),
            role=data["role"],
        )
        session.add(user)
        await session.flush()  # da dobijemo ID korisnika ako je potrebno za relacije
        logger.info(f"Dodajemo korisnika: {data['email']}")
    else:
        logger.info(f"Korisnik već postoji - preskačem: {data['email']}")


async def seed(session: AsyncSession) -> None:
    async with AsyncSessionLocal() as session:
        # 1. Filmovi
        for m in INITIAL_MOVIES:
            await _seed_movie(session, m)

        # 2. Korisnici
        for u in INITIAL_USERS:
            await _seed_user(session, u)

        await session.commit()
        logger.info("Seed uspješno završen! 🍿🚀")


async def main() -> None:
    """Entry point koji rješava loop i zatvaranje engine-a."""
    async with AsyncSessionLocal() as session:
        await seed(session)
    # Čisto zatvaranje poola (sprječava Windows AttributeError)
    await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
