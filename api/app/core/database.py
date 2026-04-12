# =============================================================
#           SQLAlchemy engine, session factory i Base model
# =============================================================
#
# Kako se spajamo na bazu i kako kreiramo sesije
# 1. engine  - koristi onaj URL koji je definiran u configu (settings.DATABASE_URL) koji
#              mu kaze da koristi asyncpg driver tj. da se spaja asinkrono
# 2. session factory - "tvornica" za kreiranje sesija
# 3. Base - temelj za sve tablice u SQLAlchemy-u (Deklarativna bazna klasa)
#
# koristenje: from app.core.database import Base
#                  -> za modele:  class User(Base): ...
#             from app.core.database import AsyncSessionLocal
#                  -> za deps.py: async with AsyncSessionLocal() as session: ...

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

# 1.
engine = create_async_engine(settings.DATABASE_URL, pool_pre_ping=True)

# 2.
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,  # koristi AsyncSession umjesto običnog Session
    expire_on_commit=False,  # ne "gasi" objekte nakon commit-a, korisno za asinkrone
)


# 3.
class Base(DeclarativeBase):
    pass
