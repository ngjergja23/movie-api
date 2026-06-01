# =============================================================
#           DB upiti za User model
# =============================================================

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.schemas.user import UserUpdate


async def get_by_email(db: AsyncSession, email: str) -> User | None:
    """Dohvati korisnika po email-u (za login)."""
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_by_id(db: AsyncSession, user_id: int) -> User | None:
    """Dohvati korisnika po ID-u (za JWT verifikaciju)."""
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()


async def get_all(db: AsyncSession) -> list[User]:
    """Dohvati sve korisnike, sortirano po ID-u."""
    result = await db.execute(select(User).order_by(User.id))
    return list(result.scalars().all())


async def create(db: AsyncSession, user: User) -> User:
    """Spremi novog korisnika u bazu."""
    db.add(user)
    await db.flush()
    return user


async def update(db: AsyncSession, user_id: int, schema: UserUpdate) -> User | None:
    """Djelomično ažuriraj korisnika (role, is_active)."""
    user = await get_by_id(db, user_id)
    if not user:
        return None
    for field, value in schema.model_dump(exclude_none=True).items():
        setattr(user, field, value)
    await db.flush()
    return user


async def delete(db: AsyncSession, user_id: int) -> bool:
    """Trajno obriši korisnika iz baze."""
    user = await get_by_id(db, user_id)
    if not user:
        return False
    await db.delete(user)
    await db.flush()
    return True
