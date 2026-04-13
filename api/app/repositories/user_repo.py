# =============================================================
#           DB upiti za User model
# =============================================================

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User


async def get_by_email(db: AsyncSession, email: str) -> User | None:
    """Dohvati korisnika po email-u (za login)."""
    result = await db.execute(select(User).where(User.email == email))
    return result.scalar_one_or_none()


async def get_by_id(db: AsyncSession, user_id: int) -> User | None:
    """Dohvati korisnika po ID-u (za JWT verifikaciju)."""
    result = await db.execute(select(User).where(User.id == user_id))
    return result.scalar_one_or_none()
